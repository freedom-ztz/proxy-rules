# 规则发布与客户端排错

## 从一次请求看分流

1. 在 Clash 规则模式，Mihomo 先决定 DIRECT、REJECT 或「🌐 海外出口」。依次匹配本机与局域网、公司、自定义拦截、自定义直连、强制代理、AI、订阅域名、国内 GeoSite、海外 GeoSite、Telegram IPv4 网段，最后 `MATCH,DIRECT`。订阅域名保留海外出口策略。未知域名默认直连。
2. 选择海外出口时，走用户当前选中的线路。只有两条 AI 分流线路还要由香港 Xray 按域名判断是否转给落地。AI 排除项优先，命中后走普通香港出口。普通直连和全中转的去向见[路径表](fleet.md)。
3. 公司域名直连、走系统 DNS 并排除 Fake-IP。海外分类使用经策略组访问的加密解析。此前造成订阅打不开的专用 DNS 配置已经撤除。不要将公司例外、订阅域名路径和全局 DNS 相互替代。

## 日常域名变更

| 维护点 | 使用场景 |
| --- | --- |
| [company.list](../rules/company.list) | 公司直连、系统 DNS 和 Fake-IP 例外 |
| [direct.list](../rules/direct.list) | 仅强制直连 |
| [proxy.list](../rules/proxy.list) | 强制走选择的节点 |
| [reject.list](../rules/reject.list) | 拒绝连接 |
| [ai.list](../rules/ai.list) | 补充 AI 分类 |
| [ai-exclude.list](../rules/ai-exclude.list) | 排除香港的 AI 特殊出站 |
| [policy.yaml](../config/policy.yaml) | 公共分类、版本、默认出口 |
| [domains.yaml](../tests/domains.yaml) | 自定义规则归属样例。none 表示未命中自定义项，之后还可能命中公共分类 |

1. 修改前检查是否已有上级后缀覆盖或与其他列表冲突。精确主机用 `DOMAIN,api.example.com`，含子域名用 `DOMAIN-SUFFIX,example.org`。小写，不带协议、路径、通配符和出口名。已有正则限特定区域 API。新增例外时同步修改测试。
2. 在根目录运行 `python3 -B scripts/check.py` 和 `git diff --check`。审查准确的暂存文件，提交到目标分支。GitHub Actions 检查语法、冲突和样例。CI 通过后仍需验证香港实际生效版本。
3. 香港 `proxy-sync.timer` 约每 5 分钟读取 main。只接受向前推进的提交。整份下载归档上限 2,000,000 字节，白名单数据文件每份上限 160,000 字节。只解析六张列表、策略和测试数据。文档与仓库脚本不会成为线上可执行代码，但大文件仍能导致整个同步失败。
4. 同步端每天检查 MetaCubeX 的 GeoSite 和 GeoIP，读取 OpenAI、Anthropic、Google DeepMind 和 Telegram IPv4 分类。输出六个 HTTP 规则集，AI 排除留在服务端处理。公共数据量会变化。香港部署的校验器与仓库校验器分开维护，变更格式时两侧都要兼容。
5. 发布前检查 Xray、临时路由接口、独立 Mihomo 配置以及实际匹配。变更按需持久化到面板模板和运行配置并热加载。发布后校验有效订阅、停用状态及出口。失败看 Telegram 和同步日志，必要时按[恢复流程](maintenance.md)回退。
6. 比较 main 与 `python3 -B scripts/ops.py --role hk` 的修订号、最近巡检时间。在客户端核对规则集更新时间、连接命中项和实际出口。客户端通常每 10 分钟刷新 provider。首次接入、策略顺序、DNS、嗅探、节点变化要刷新完整订阅；只更新 provider 无法应用这些结构变化。

## Chrome 全局可用，规则模式打不开 YouTube

先确认模式、TUN、浏览器连接元数据与命中项。当应用仅交给核心一个 IP，域名分类可能无法命中，最后走 DIRECT。交接时的生效配置位于订阅 YAML 顶层 `sniffer`，由香港 `/opt/proxy-sync/render.py` 生成。Mac 上还需检查 Clash Verge 实际运行配置和本地覆写。

```yaml
sniffer:
  enable: true
  parse-pure-ip: true
  force-dns-mapping: false
  override-destination: false
  sniff:
    TLS:
      ports: [443]
    QUIC:
      ports: [443]
```

检查发起新连接后能否识别主机名，并确认目标地址保留。用独立实例分别发送针对 YouTube 的 TLS ClientHello 和 QUIC Initial，连接目标只给 IPv4。验证代理命中和原地址；再实际访问网页、图片和视频。识别不到部分连接的域名时，结合实际症状检查，避免扩大到所有 Google IP 或禁用全部 QUIC。

基准测试覆盖国内电商与搜索、公司、GitHub、Google、YouTube、三类 AI、Telegram IPv4 和未知域名。样例数量可变。保留移除 TLS 或 QUIC 后测试能失败的反向检查。出口验证只说明请求路径，不能保证 AI 登录、地区资格或模型可用。

## OpenWrt 旁路由

在局域网内核对当前 OpenClash 配置、启用订阅和 MetaCubeXD 规则模式。先备份 UCI 与有效配置，保留原有 DNS、透明代理、绕过与局域网访问设置。检查链接对应当前有效账号，不要继续沿用旧账号的本地缓存。使用原始 Clash 订阅，避免二次转换丢弃 provider 和 sniffer。先在临时目录测试核心加载，再切换；检查组、实际选择、国内直连和海外请求。失败恢复 UCI 与旧文件。历史已更新过旁路由，交接复查时 SSH 连接被关闭，当前绑定和规则版本仍需现场核对。
