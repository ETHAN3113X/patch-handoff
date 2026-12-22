# MITNC · Release decision guide

[Home](../README.md) · [Skill licenses](../THIRD_PARTY_NOTICES.md) · [Publication setup](GITHUB-SETUP.md) · [Applied license](../LICENSE)

MITNC-1.0 means **MIT + NO CLAUDE**. The upstream license excludes certain entities and uses linked to Anthropic from its grant, and includes terms on onward sharing and independent users. Check the actual language for the workflow you plan. [Pinned MITNC-1.0 text](https://github.com/the-shop/mitnc/blob/c60939f0d38bcd3368c16680de33d2cf96adb87a/LICENSE) · [Independent-use discussion](https://github.com/the-shop/mitnc/issues/15)

```mermaid
flowchart TD
    A["Identify the exact files to release"] --> B{"Can you grant rights for each file?"}
    B -->|"Unsure"| C["Separate third-party or client material"]
    B -->|"Yes"| D["Review pinned terms and data paths"]
    D --> E["Record approval for that release"]
```

| Check | Evidence to keep |
| --- | --- |
| **Ownership** | Rights holder, precise file list, third-party material and existing agreements. |
| **Scope** | Release revision, intended downstream use and external processing path. |
| **Compatibility** | Existing licenses, copyright notices, prior releases and downstream obligations. |
| **Publication** | Approved wording, destination and reviewer decision. |

> [!NOTE]
> MITNC is a custom source-available license. Repository and network controls still govern whether someone can access or send the files. The bundled Skills keep their upstream MIT notices. [Open Source Definition](https://opensource.org/osd)

中文提示：优先评估权利完整、可独立公开的自产小工具、合成示例或原创动效预设。原件、客户资产和第三方素材的授权单独审核。记录批准后，只对明确允许的版本使用对应策略。

Patch Handoff applies [MITNC-1.0](../LICENSE) to its original code and documentation. The two bundled third-party Skills remain MIT under their original notices. Local installation and project policy restrict supported client operation. A public GitHub repository remains readable over HTTP; these controls do not verify or prevent outside harvesting, retention or training.
