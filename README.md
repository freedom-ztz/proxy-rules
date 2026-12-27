# proxy-rules

个人分流规则。公共分类交给社区维护，这里只记录需要补充或覆盖的域名。

**当前仓库只发布规则文件，尚未接入线上服务。** 提交后不会自动改变任何设备的网络设置。

## 在 GitHub 上更新域名

点击下表中的文件，点铅笔编辑，按现有格式每行添加一条规则，最后点 **Commit changes**。删除规则时删掉对应行即可。以 `#` 开头的行是注释。

| 场景 | 编辑文件 | 预期行为 |
| --- | --- | --- |
| 办公域名 | [company.list](rules/company.list) | 仅办公配置使用，直连、系统 DNS、排除 Fake-IP |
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

使用小写域名，不加协议、路径、端口或末尾的策略名。不要使用 `*.example.org`。只有精确匹配和后缀匹配都无法表达时才使用 `DOMAIN-REGEX`，并在 [测试样例](tests/domains.yaml) 中补充应该命中和不应该命中的域名。

## 规则如何组合

[配置文件](config/policy.yaml) 声明公共 AI 分类和两种配置。标准配置跳过公司列表，办公配置启用公司列表。具体使用哪种配置由部署端决定。

- 客户端依次匹配公司、拦截、直连、代理、AI 和公共地区规则。避免将同一个域名同时加入相互冲突的列表。
- AI 转发先检查排除列表，再检查补充列表与公共 AI 分类。排除列表只控制 AI 出口，不决定客户端是否直连。
- 未命中自定义规则时，继续使用设备本身的分流策略。空列表可跳过。
- 这里的文件不含完整客户端配置。Mihomo 可按 `classical` 文本规则集使用非空列表。Xray 需将规则转换为对应的域名匹配格式。

公共 AI 分类来自 V2Fly 的 [OpenAI](https://github.com/v2fly/domain-list-community/blob/master/data/openai)、[Anthropic](https://github.com/v2fly/domain-list-community/blob/master/data/anthropic) 和 [Google DeepMind](https://github.com/v2fly/domain-list-community/blob/master/data/google-deepmind)。客户端可搭配 [MetaCubeX 完整版 GeoSite](https://github.com/MetaCubeX/meta-rules-dat) 使用。登录服务可能被多个应用共用，调整前应检查影响范围。

仓库和提交历史公开。只提交允许公开的域名，订阅链接、账号信息、内部地址和访问凭据请留在本地。
