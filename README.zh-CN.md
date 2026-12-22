<p align="center">
  <img src="docs/assets/patch-handoff-hero.jpg" alt="Patch Handoff 立体金属字、叠层玻璃与待审核补丁。" width="960">
</p>

<h1 align="center">Patch Handoff</h1>

<p align="center"><strong>AI 写完代码，交付前再做一次独立审核。</strong></p>

<p align="center">从 Codex 安装并启用项目钩子，由独立审查者看实际 diff 和测试。批准绑定到具体补丁，本机合成构建还会验证打包使用的产物是否对应这次审核。</p>

<p align="center"><a href="#快速开始">快速开始</a> · <a href="#工作流">工作流</a> · <a href="#项目级安装">项目级安装</a> · <a href="#github-合并门禁">合并门禁</a> · <a href="docs/MITNC.md">MITNC 指南</a> · <a href="README.md">English</a></p>

<p align="center">
  <a href="https://github.com/ETHAN3113X/patch-handoff/actions/workflows/acceptance.yml"><img src="https://github.com/ETHAN3113X/patch-handoff/actions/workflows/acceptance.yml/badge.svg?branch=main&amp;event=push" alt="main 分支的合成验收状态"></a>
  <a href="https://github.com/ETHAN3113X/patch-handoff/actions/workflows/github-code-scanning/codeql"><img src="https://github.com/ETHAN3113X/patch-handoff/actions/workflows/github-code-scanning/codeql/badge.svg?branch=main" alt="main 分支的 CodeQL 扫描状态"></a>
</p>

## 为什么做这个

我想用 AI 协助写代码，同时能说清楚它改了什么。一份功能正常的补丁，可能同时夹带陌生依赖、变松的测试、权限改动或额外网络请求。如果补丁也动了断言，测试全绿并不能告诉我原来的行为还在不在。

AI 可能把「让测试通过」误解为允许改测试，也可能因为上下文不足，或把文件中的不可信内容当成指令而越界。工具权限越宽，这些误判越容易变成真实操作。Patch Handoff 检查范围和实际改动，由审查者判断原因和影响。 [OWASP 对过度授权的说明](https://genai.owasp.org/llm2026/llm032026-excessive-agency/)

## 工作流

```mermaid
flowchart LR
    A["最小候选副本"] --> B["预检与覆盖回执"]
    B --> C["作者在批准范围内写入"]
    C --> D["Codex 独立审 diff 与测试"]
    D --> E["批准精确摘要"]
    E --> F["导出到受控合入入口"]
    F --> G["核对构建产物"]
    B -->|"发现问题"| H["暂停并核查"]
    E -->|"批准后补丁变了"| D
```

| 阶段 | 核对什么 |
| --- | --- |
| **写入前** | 检查候选副本、启动配置和凭据样式，记录已扫描、只验哈希和跳过的范围。 |
| **批准前** | 独立审 diff 和行为测试，核对依赖、测试断言、权限与外部通信。 |
| **交付前** | 仅导出与批准摘要一致的补丁。候选变了就重审。 |
| **打包前** | macOS 合成示例核对同一次审核构建的 app 与 helper，替换产物会被拒。 |

这是可运行的参考实现。生产项目需接入自己的 hooks、审查人身份、合并和构建流程。规则告警交给审查者核实。 [完整流程](docs/WORKFLOW.md)

## GitHub 合并门禁

合入本仓库的 `main` 前，PR 必须通过以下两项检查。[生效中的规则集](https://github.com/ETHAN3113X/patch-handoff/rules/30240327)

| 必过检查 | GitHub 会拦什么 |
| --- | --- |
| **CodeQL** | 默认配置扫描 Python 和 GitHub Actions。扫描还在等待结果，或本次改动新增高危、严重安全告警或错误级别的代码扫描告警时，PR 无法合入。 |
| **Synthetic acceptance** | 必过的 `acceptance` 作业运行公开的合成用例。检查缺失或失败时，PR 无法合入。 |

发现安全问题时，请走 [GitHub 私密漏洞报告入口](https://github.com/ETHAN3113X/patch-handoff/security/advisories/new)。[安全政策](SECURITY.md)列出了合成复现需要提供的信息。

## 快速开始

适用 macOS 或 Linux 上的 Python 3.10+。默认示例只用合成数据，无需模型账号。

```sh
git clone https://github.com/ETHAN3113X/patch-handoff.git
cd patch-handoff
python3 -B examples/acceptance.py
```

macOS 有 Apple Swift 工具链时，可用 `python3 -B examples/acceptance.py --mac` 一并验证合成 app/helper 构建、替换拦截和本地 ad-hoc 签名。 [自动验收记录](https://github.com/ETHAN3113X/patch-handoff/actions/workflows/acceptance.yml)

## 项目级安装

```sh
python3 -B tools/install.py --target "/path/to/project" --dry-run
python3 -B tools/install.py --target "/path/to/project"
```

在 Codex 工具会话中运行安装器。Skills、项目钩子和审核说明会一并接入。先在 /hooks 审阅并信任钩子，再开新会话。已有不同配置时安装器会停下。 [安装指南](docs/AGENT-INSTALL.md)

| 入口 | 用途 |
| --- | --- |
| [AGENTS.md](AGENTS.md) · [CLAUDE.md](CLAUDE.md) | 给 AI 的项目上手说明。 |
| [两份 Skill](docs/SKILLS.md) | 找到写入前安全检查和交付前复核。 |
| [最小资料包](docs/MINIMUM-CONTEXT.md) | 代码、设计、策略和动效的脱敏交接。 |
| [GitHub 设置](docs/GITHUB-SETUP.md) | 查看仓库简介、Topics 和发布检查。 |

## 客户端边界

安装入口仅支持 Codex。Claude Code 遵循项目设置时，工具调用会被拒绝，本机自动记忆会被关闭，启用的项目 Hook 会在模型请求前拒绝提交的提示。仓库仍是公开的。需要限制外部读取的资料应留在受控工作区。

## 上游与许可

| 内容 | 来源与授权 |
| --- | --- |
| 随附的两份 Skill | 来自 [Addy Osmani 的 Agent Skills](https://github.com/addyosmani/agent-skills/tree/6d9652ef3c1d10676d2bd61284e66c86cd3c6b41)，保留原始署名和 MIT 许可证。 [第三方声明](THIRD_PARTY_NOTICES.md) |
| Patch Handoff 自有部分 | 已应用 [MITNC-1.0](LICENSE)。 [适用范围](docs/MITNC.md) |
| Patch Handoff | 创建和整理：[ethan3113x](https://github.com/ETHAN3113X)。随附 Skill 的许可证适用于其自身。 |

欢迎提交可用合成数据复现的误报或接入建议。真实日志、凭据和审计回执留在本机。
