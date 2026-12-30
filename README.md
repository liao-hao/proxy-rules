# proxy-rules

从 [OpenAI 官方列表](https://openai.com/chatgpt-voice.json) 生成 ChatGPT 语音 IP 规则。GitHub Actions 每日 03:23 UTC 构建，内容变化时才提交。

| 用途 | 订阅地址 |
| --- | --- |
| Mihomo `ipcidr` | https://raw.githubusercontent.com/liao-hao/proxy-rules/main/rules/chatgpt-voice.list |
| Surge / Mihomo `classical` | https://raw.githubusercontent.com/liao-hao/proxy-rules/main/rules/chatgpt-voice-classical.list |

## 使用

把 `Proxy` 换成已有策略名，规则放在通用分流和兜底之前。按目标 IP 匹配，可同时覆盖 UDP 语音及 TCP 回退。普通域名请求不会因这条规则额外发起 DNS 查询。

### [Mihomo](https://wiki.metacubex.one/config/rule-providers/)

```yaml
rule-providers:
  chatgpt-voice:
    type: http
    behavior: ipcidr
    format: text
    url: https://raw.githubusercontent.com/liao-hao/proxy-rules/main/rules/chatgpt-voice.list
    path: ./rule_set/chatgpt-voice.list
    interval: 86400
    proxy: Proxy

rules:
  - RULE-SET,chatgpt-voice,Proxy,no-resolve
```

### [Surge](https://manual.nssurge.com/rules/ruleset.html)

```ini
[Rule]
RULE-SET,https://raw.githubusercontent.com/liao-hao/proxy-rules/main/rules/chatgpt-voice-classical.list,Proxy,no-resolve
```

## 新增规则

在 `sources.json` 顶层添加一个同级条目，键名决定输出文件名。例如将以下示例的 URL 换为公开的纯域名列表地址。

```json
{
  "example": {
    "url": "https://example.org/domains.txt",
    "parser": "text_lines",
    "behavior": "domain",
    "min_entries": 1
  }
}
```

- `text_lines` 每行一个 CIDR（`ipcidr`）或精确域名（`domain`），忽略空行和 `#` 注释。`openai_prefixes_json` 提取 `prefixes` 中的 `ipv4Prefix` 和 `ipv6Prefix`。
- 可在 `manual/<名称>.txt` 按相同纯文本格式补充条目。上游去重后须达到 `min_entries`（默认 1）才合并手工条目。下载、解析或数量检查失败时保留原文件。
- 只需 Python 3 标准库。运行以下命令生成 `rules/<名称>.list` 和 `rules/<名称>-classical.list`，也可在 Actions 手动运行 **Update rules**。

```sh
python3 -m unittest discover -s tests
python3 scripts/build.py
```
