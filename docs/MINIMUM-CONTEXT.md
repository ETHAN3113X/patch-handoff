# Minimum context · 最小资料包

[Home](../README.md) · [Workflow](WORKFLOW.md) · [Install](AGENT-INSTALL.md)

```mermaid
flowchart LR
    S["Local original"] --> A["Approved synthetic or redacted brief"]
    A --> B["Author works on the brief"]
    B --> C["Output returns for local review"]
```

原件留在获准的工作区。提供具体任务所需的最小信息，再检查附件是否带有隐藏图层、批注、账户路径、真实链接或元数据。

| 用途 | 最小输入 | 本机回审 |
| --- | --- | --- |
| **Code** | 合成输入、函数签名、预期结果、失败条件、允许修改的路径。 | 核对 diff、测试、依赖、权限与外部通信。 |
| **Design** | 虚构用户、线框、占位文案、断点与可访问性约束。 | 替换正式素材，复核断点、键盘路径和错误状态。 |
| **Strategy** | 一个决策问题、匿名选项、合成数字和约束。 | 代入真实业务限制，核对假设和结论。 |
| **Motion graphics** | 时间轴、帧率、占位图形、关键帧与交付规格。 | 本机复核字体、素材权利、音轨、时序和文件元数据。 |

## Copyable brief

```text
Goal:
Allowed input:
Allowed changes:
Protected files or data:
Expected output:
Independent acceptance check:
```

Ask the author to identify a specific missing field before adding more context. Check the account's model-improvement setting separately from the decision to send data. [Anthropic privacy setting](https://privacy.claude.com/en/articles/12109829-how-do-i-change-my-model-improvement-privacy-settings)
