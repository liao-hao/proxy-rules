# 维护指南

## 本地验证

在仓库根目录使用 Python 3 运行以下命令，只需标准库。单元测试可离线运行，构建时会下载 [sources.json](sources.json) 中的上游数据。

```sh
python3 -m unittest discover -s tests -v
python3 scripts/build.py
git status --short
```

构建会写入 `rules/<名称>.list` 和 `rules/<名称>-classical.list`。请修改来源或生成逻辑，直接编辑生成文件的改动会在下次构建时被覆盖。

## 添加规则源

在 [sources.json](sources.json) 顶层添加与 `chatgpt-voice` 同级的条目。键名决定文件名和订阅地址，已发布的键名请保持不变。下面以纯文本域名列表为例，使用时替换示例名称和 URL。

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

| 来源 | `parser` | `behavior` |
| --- | --- | --- |
| OpenAI 语音 JSON 的 `prefixes` 数组，读取 `ipv4Prefix` 和 `ipv6Prefix` | `openai_prefixes_json` | `ipcidr` |
| 每行一个 IPv4 或 IPv6 CIDR | `text_lines` | `ipcidr` |
| 每行一个精确域名 | `text_lines` | `domain` |

纯文本会忽略空行和 `#` 后的注释。要手工补充条目，在 `manual/<名称>.txt` 中按相同的纯文本格式填写。上游数据去重后须先达到 `min_entries`（默认 1），手工条目不计入这个门槛。所有来源校验通过后才会写入文件。

## 发布

拉取请求会运行测试和构建。合入 `main` 后，规则源、手工条目、脚本、测试或工作流的变更会触发 [Update rules](https://github.com/liao-hao/proxy-rules/actions/workflows/update-rules.yml)。只有主分支会自动提交变化的规则文件。

维护者也可以在 Actions 中选择 **Update rules → Run workflow**，在 `main` 上手动刷新。公开仓库连续 60 天没有活动时，GitHub 会[停用定时工作流](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule)，可在同一页面重新启用。
