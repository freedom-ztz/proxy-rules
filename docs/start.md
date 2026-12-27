# 换机接手

新机器只需要仓库、私有交接目录和获得授权的 SSH 身份。线上定时任务在 VPS 上运行，日常维护无需旧电脑常开。暂时没有主机权限时仍可离线检查规则和阅读操作记录。

## 首次使用

1. 克隆 [freedom-ztz/proxy-rules](https://github.com/freedom-ztz/proxy-rules)，在根目录读 [AGENTS.md](../AGENTS.md)。安装 Python 3、Git 和 OpenSSH。仓库脚本只用标准库。
2. 从车主的安全存储取回单独交付的 `proxy-rules-private`。检查 SSH 配置文件中的主机别名、跳板和身份路径。把目录内容放在 `~/.config/proxy-rules/`。避免覆盖新电脑上已有的配置。目录权限 700，文件 600。
3. 通过现有安全渠道恢复 SSH 身份，或从服务商控制台授权新电脑的公钥。将私有配置里的 IdentityFile 指向实际身份。主机公钥变更须用控制台或另一个可信来源核实，保留严格主机校验。GitHub 写入权限与服务器登录权限各自独立。
4. 进入仓库运行以下命令。跨机器检查会通过五个固定别名访问现有服务器，不下载账号或配置。先确认连接的是正确环境。

```sh
git status --short --branch
git log -1 --oneline
python3 -B scripts/check.py
python3 -B scripts/ops.py --role hk
python3 -B scripts/ops.py
```

| SSH 别名 | 职责 | 连接路径 |
| --- | --- | --- |
| pr-hk | 香港订阅、分流、统一管理、监控 | 直接管理 |
| pr-sg | 新加坡 | 经香港跳板 |
| pr-rn | 美国 RackNerd | 经香港跳板 |
| pr-cn2 | 美国优化入口 | 直接管理 |
| pr-isp | 美国 ISP 出口 | 独立管理，业务经美国内网 |
| pr-router | 本地 OpenWrt 旁路由 | 仅在相应局域网，单独按需检查 |

`--role` 使用 hk、sg、rn、cn2 或 isp。服务器脚本中美国入口的内部角色常用 `us`。如需其他位置，用 `--config` 指定已核实的私有 SSH 配置，并同步调整其中的 UserKnownHostsFile。工具始终按非交互模式连接。逐台输出 JSON，`check` 为空代表所检查的项目通过。非零退出时按角色查连接或服务。脚本只检查服务、作业结果、采样新鲜度、规则版本及回执等，不主动制造代理流量。真正的出口测试见[验收流程](maintenance.md)。

日常登录可用以下命令。

```sh
ssh -F ~/.config/proxy-rules/ssh_config pr-hk
```

## 缺少旧资料时

通过车主的服务商库存、已授权管理机和可信主机公钥重建上述别名。入口机用只读方式核对 `/opt/test-quota/node` 与角色，ISP 通过内网出口配置识别。保留已知可用的管理会话直至新连接验证成功。缺一台时明确标记缺口，先检查其余机器。无法从此仓库还原登录权限。

## 第一轮对照

- 对比本地 HEAD、远程 main 与香港汇报的 `rules_commit`。提交后允许一个同步周期。若策略内容相同，只需修订号前移。
- 香港看 `seatctl status`、监控与订阅公网巡检。该命令会复核入口限制。只做纯读取时用上述 ops 脚本。
- 区分 [现行设计](fleet.md) 和 [时间线](history.md)。早期七节点和过渡期八账号都已变更。账号、节点和主机数量不可相互替代。
- 生产安装脚本和状态以各机为准。此仓库提供规则、维护方法与只读巡检。灾难恢复还需要受限备份和原密钥。

给下一位 agent 的起始任务可直接写成「读 AGENTS.md，按 docs/start.md 做只读巡检，对比现状和交接记录，列出差异。暂不修改线上。」
