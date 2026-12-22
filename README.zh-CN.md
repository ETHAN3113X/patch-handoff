# Patch Handoff

[English](README.md)

Claude Code 交付防篡改检查、Codex 独立审核和 MITNC 发布指南。

让 AI 在最小副本里写，由独立审查者复核实际 diff 和测试。批准绑定到精确补丁，补丁变了就得重审。示例能导出获准补丁，并演示如何把打包产物绑定到审核后的本机构建。

## 先跑合成验收

在仓库根目录运行。需要 macOS 或 Linux 上的 Python 3.10+。

```sh
python3 -B examples/acceptance.py
```

验收覆盖副本预检、受保护测试和锁文件、凭据输出脱敏、无批准和旧批准拦截，以及获准补丁导出。macOS 已有 Apple Swift 工具链时，追加 `--mac` 可验证合成 `.app` 和 helper 的构建、替换拦截及本地 ad-hoc 签名。

## 只装到项目里

```sh
git clone https://github.com/ETHAN3113X/patch-handoff.git
cd patch-handoff
python3 -B tools/install.py --target "/path/to/project" --agent both --dry-run
python3 -B tools/install.py --target "/path/to/project" --agent both
```

只用一个客户端时，选择 `codex` 或 `claude-code`。安装脚本将两份固定版本的 Skill 放入对应项目目录，将可运行示例与指南放入 `tools/patch-handoff/`。遇到不同内容的现有文件时会停止。

新项目需要同时启用审查说明时，在预览和安装命令加 `--activate`。它只创建缺少的项目级说明文件，遇到已有不同说明会停下。安装后从目标项目根目录开新会话。需要明确触发时，Codex 可使用 `$security-and-hardening` 和 `$code-review-and-quality`，Claude Code 可使用 `/security-and-hardening` 和 `/code-review-and-quality`。

在目标项目根目录验收：

```sh
python3 -B tools/patch-handoff/examples/acceptance.py
```

AI 打开本仓库时从 [AGENTS.md](AGENTS.md) 或 [CLAUDE.md](CLAUDE.md) 读起。详细步骤见 [AI 与团队安装指南](docs/AGENT-INSTALL.md)。

## 自动验收和交付

本仓库的 [GitHub Actions 工作流](.github/workflows/acceptance.yml) 在 main 推送和 PR 时跑合成验收。团队在获准的本机执行器里，可以用 `guard.py check` 检查候选，再让独立审查者批准，最后用 `guard.py export` 导出匹配该批准的补丁。旧批准或缺少批准时停止。 [终端自动化步骤](docs/AGENT-INSTALL.md#4-terminal-automation--终端自动化)

| 想了解 | 入口 |
| --- | --- |
| 预检、权限、测试、依赖和可疑出站检查 | [交付流程](docs/WORKFLOW.md) |
| 写入前的安全检查与交付前的代码审查 | [security-and-hardening](skills/security-and-hardening/SKILL.md) · [code-review-and-quality](skills/code-review-and-quality/SKILL.md) |
| 代码、设计、策略和动效的最小上下文 | [资料包模板](docs/MINIMUM-CONTEXT.md) |
| MITNC 许可选择与发布检查 | [MITNC 指南](docs/MITNC.md) |

这里提供可运行的合成参考门禁。生产环境的原生 hooks、审查人身份、受保护分支和打包路径须另外接入并验收。两份上游 Skill 保留原始 MIT 署名与许可证，见 [第三方声明](THIRD_PARTY_NOTICES.md)。
