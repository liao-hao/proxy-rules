# ChatGPT 语音分流规则

[![更新规则](https://github.com/liao-hao/proxy-rules/actions/workflows/update-rules.yml/badge.svg?branch=main)](https://github.com/liao-hao/proxy-rules/actions/workflows/update-rules.yml)

ChatGPT 语音可能直接连接服务器 IP，已有的 OpenAI 域名规则会漏掉这部分流量。本项目每天从 [OpenAI 官方 IP 列表](https://openai.com/chatgpt-voice.json) 生成 Mihomo 和 Surge 可用的分流规则。

## 订阅地址

右键或长按文件名即可复制订阅链接。两份规则覆盖相同的 IP，按客户端选择一份。

| 客户端 | 规则格式 | 订阅链接 |
| --- | --- | --- |
| Mihomo | `ipcidr` · 纯 CIDR | [chatgpt-voice.list](https://raw.githubusercontent.com/liao-hao/proxy-rules/main/rules/chatgpt-voice.list) |
| Surge、Mihomo | `classical` · 逐条 IP 规则 | [chatgpt-voice-classical.list](https://raw.githubusercontent.com/liao-hao/proxy-rules/main/rules/chatgpt-voice-classical.list) |

## 快速配置

把示例里的 `Proxy` 换成已有的、支持 UDP 转发的策略名。将语音规则放在通用分流和兜底规则之前，保留原有 ChatGPT 域名规则。

### Mihomo

将以下条目合并到现有的 `rule-providers` 和 `rules` 中。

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

`proxy` 指定下载规则时使用的策略，能直连 GitHub 时可省略。语音连接使用 `RULE-SET` 中指定的策略。详见 [Mihomo 规则集合文档](https://wiki.metacubex.one/config/rule-providers/)。

### Surge

将以下规则加入现有的 `[Rule]` 段。

```ini
RULE-SET,https://raw.githubusercontent.com/liao-hao/proxy-rules/main/rules/chatgpt-voice-classical.list,Proxy,no-resolve,update-interval=86400
```

Surge 需要带有 `IP-CIDR` 或 `IP-CIDR6` 前缀的规则，请使用文件名带 `-classical` 的版本。详见 [Surge 规则集文档](https://manual.nssurge.com/rules/ruleset.html)。

## 验证分流

发起一次新的 ChatGPT 语音通话，在客户端的连接记录里查看目标 IP、命中规则和最终策略。按 [OpenAI 网络说明](https://help.openai.com/zh-hans-cn/articles/9247338-network-recommendations-for-chatgpt-errors-on-web-and-apps)，语音优先使用 UDP 3478，无法使用 UDP 时可回退到 TCP 443。

两份规则都按目标 IP 匹配，不限制端口。发往列表内 IP 的其他流量也会命中。`no-resolve` 避免为了匹配这条规则而额外查询 DNS。

## 更新与维护

[GitHub Actions](https://github.com/liao-hao/proxy-rules/actions/workflows/update-rules.yml) 计划每天北京时间 11:23（03:23 UTC）检查上游。仅当内容变化时才提交，下载或校验失败时保留上一版。示例中的客户端每 24 小时刷新一次。

本地构建、添加规则源和手工补充条目见[维护指南](CONTRIBUTING.md)。
