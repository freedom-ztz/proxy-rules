"""Read-only inventory via preconfigured SSH aliases. Standard library only."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

ROLES = ("hk", "sg", "rn", "cn2", "isp")

# This code runs on a target only when the operator invokes this tool.
# No credentials, connection metadata, user identifiers or raw logs are emitted.
REMOTE = r"""
import json, subprocess, sys, time
from pathlib import Path
role = sys.argv[1]
problems = []
result = {"role":role}
units = ["x-ui.service", "vps-meter.timer", "vps-daily-sample.timer"]
jobs = ["vps-meter", "vps-daily-sample"]
if role != "isp":
    units += ["seat-access.service", "seatstats.service", "seat-fair-check.timer",
              "pair-reset.timer", ("hk-" if role == "hk" else "") + "seat-fair.service"]
if role in ("rn","hk"):
    units += ["vps-watch.timer"]
    jobs += ["vps-watch"]
if role == "hk":
    units += ["hk-sub-order.service","vps-daily-report.timer","vps-daily-inbox.service","proxy-sync.timer"]
    jobs += ["proxy-sync","vps-daily-report"]
if role == "cn2":
    units += ["vps-daily-forward.socket"]
def prop(unit, name):
    return subprocess.check_output(["systemctl","show",unit,"-p",name,"--value"],text=True,timeout=5).strip()
def read(p):
    return json.loads(Path(p).read_bytes())
for unit in units:
    if prop(unit,"ActiveState") != "active":
        problems.append(unit)
for job in jobs:
    if prop(job+".service","Result") != "success":
        problems.append(job+".service")
result["checked_units"] = len(units)
now = int(time.time())
sample = read("/var/lib/vps-daily/data.json")["prev"]
result["sample_age_s"] = now-sample["t"]
if not -300 <= result["sample_age_s"] <= 1200:
    problems.append("old-local-sample")
if role != "isp":
    state = read("/var/lib/seat-access/applied.json")
    result["blocked_count"] = len(state["blocked"])
    if state["version"] != read("/var/lib/seat-access/feed.json")["version"]:
        problems.append("pending-policy")
if role in ("hk","rn"):
    watch = read("/var/lib/vps-watch/watch.json")
    result["watch_down"] = sum(bool(v.get("down")) for v in watch["health"].values())
    if result["watch_down"] or now-watch["last"] > 900:
        problems.append("watch")
if role=="hk":
    root=Path("/var/lib/proxy-sync")
    rev=read(root/"private/status.json")["rev"]
    if len(rev)!=40 or any(c not in "0123456789abcdef" for c in rev):
        raise ValueError("invalid revision")
    result["rules_commit"]=rev[:12]
    result["policy_active"]=(root/"active").is_file()
    notice=read(root/"private/notifications.json")
    if not result["policy_active"] or notice.get("error") or notice.get("badAudit") or notice.get("guard") or notice.get("healthFault") or (root/"private/pending.json").exists():
        problems.append("sync-or-audit")
    result["audit_age_s"]=now-notice.get("lastAudit",0)
    if result["audit_age_s"]>1800:
        problems.append("old-public-audit")
    for name in ("sg","rn","us","isp"):
        age=now-read("/var/lib/vps-daily-inbox/"+name+".json")["t"]
        if not -300<=age<=1200:
            problems.append("inbox-"+name)
        if name!="isp":
            t,v=read("/var/lib/seatstats/access-ack-"+name)
            if abs(now-t)>75 or v!=state["version"]:
                problems.append("ack-"+name)
result["check"]=problems
print(json.dumps(result))
"""


def main():
    parser = argparse.ArgumentParser(description="Check deployed services with existing SSH access")
    parser.add_argument("--config", type=Path, default=Path.home()/".config/proxy-rules/ssh_config")
    parser.add_argument("--role", choices=ROLES, help="default: all five roles")
    args = parser.parse_args()
    cfg = args.config.expanduser().resolve()
    if not cfg.is_file():
        parser.error("Missing private SSH configuration. See docs/start.md")
    failed = False
    for role in ([args.role] if args.role else ROLES):
        try:
            cmd = ["ssh", "-F", str(cfg), "-o", "BatchMode=yes",
                   "-o", "StrictHostKeyChecking=yes", "-o", "ConnectTimeout=10",
                   "pr-"+role, "python3", "-B", "-", role]
            proc = subprocess.run(cmd, input=REMOTE, text=True, capture_output=True,
                                  timeout=35, check=True)
            row = json.loads(proc.stdout)
            failed |= bool(row["check"])
            print(json.dumps(row, ensure_ascii=False), flush=True)
        except (OSError, subprocess.SubprocessError, KeyError, ValueError, TypeError) as exc:
            print(role, type(exc).__name__, "check SSH, host identity, services and local state", file=sys.stderr)
            failed = True
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
