# proxy-rules

个人分流规则与运维交接。公共分类由社区项目维护，本仓库维护自定义域名及匹配测试。

**换电脑或交给新 agent**　先读 [AGENTS.md](AGENTS.md) 和 [接手步骤](docs/start.md)。查看 [拓扑与配额](docs/fleet.md) · [账号管理](docs/accounts.md) · [分流排错](docs/routing.md) · [监控](docs/monitoring.md) · [升级与回滚](docs/maintenance.md) · [操作历史](docs/history.md)。

所有订阅使用相同规则。客户端优先匹配自定义规则和公共分类，未匹配的流量默认直连。

## 在 GitHub 上更新域名

点击下表中的文件，点铅笔编辑，按现有格式每行添加一条规则，最后点 **Commit changes**。删除规则时删掉对应行即可。以 `#` 开头的行是注释。

| 场景 | 编辑文件 | 预期行为 |
| --- | --- | --- |
| 办公域名 | [company.list](rules/company.list) | 统一直连、系统 DNS、排除 Fake-IP |
| 需要直连 | [direct.list](rules/direct.list) | 由客户端直连 |
| 需要代理 | [proxy.list](rules/proxy.list) | 跟随当前选择的代理 |
| 补充 AI 域名 | [ai.list](rules/ai.list) | 客户端走代理，启用 AI 分流时再使用 AI 出口 |
| 取消 AI 中转 | [ai-exclude.list](rules/ai-exclude.list) | 保留普通出口，跳过 AI 专用转发 |
| 拦截域名 | [reject.list](rules/reject.list) | 拒绝访问 |

## 选择匹配方式

```text
# 只匹配 api.example.com
DOMAIN,api.example.com

# 匹配 example.org 本身和所有子域名
DOMAIN-SUFFIX,example.org
```

使用小写域名，不加协议、路径、端口或末尾的策略名。不要使用 `*.example.org`。仅保留已有的区域 API 正则，新增域名使用上面两种格式。可在 [匹配样例](tests/domains.yaml) 中增加测试。

## 规则如何组合

[配置文件](config/policy.yaml) 声明公共 AI 分类、Telegram IP 分类和默认出口。配置和测试文件采用兼容 JSON 的 YAML 写法。

- 客户端依次匹配公司、拦截、直连、代理、AI 和公共地区规则。避免将同一个域名同时加入相互冲突的列表。
- AI 转发先检查排除列表，再检查补充列表与公共 AI 分类。排除列表只控制 AI 出口，不决定客户端是否直连。
- 未命中自定义规则时，继续使用设备本身的分流策略。空列表可跳过。
- 这里的文件不含完整客户端配置。Mihomo 可按 `classical` 文本规则集使用非空列表。Xray 需将规则转换为对应的域名匹配格式。

公共 AI 分类来自 V2Fly 的 [OpenAI](https://github.com/v2fly/domain-list-community/blob/master/data/openai)、[Anthropic](https://github.com/v2fly/domain-list-community/blob/master/data/anthropic) 和 [Google DeepMind](https://github.com/v2fly/domain-list-community/blob/master/data/google-deepmind)。客户端可搭配 [MetaCubeX 完整版 GeoSite](https://github.com/MetaCubeX/meta-rules-dat) 使用。登录服务可能被多个应用共用，调整前应检查影响范围。

仓库和提交历史公开。只提交允许公开的域名，订阅链接、账号信息、内部地址和访问凭据请留在本地。


## 验证与更新

每次向 main 提交或发起合并请求时，GitHub Actions 检查语法、重复、跨列表冲突和域名测试。也可以在仓库根目录运行 `python3 -B scripts/check.py`。修改测试覆盖的域名时，请同时修改测试预期。测试里的 `none` 仅表示未命中自定义列表。

同步端每 5 分钟检查 main，并独立校验同一提交的规则数据。只有校验通过才发布。公共分类每天检查一次。支持远程规则集的 Mihomo 客户端首次刷新订阅后，通常每 10 分钟检查独立列表。使用规则模式才能应用客户端分流。通用节点链接不携带客户端分流策略。
