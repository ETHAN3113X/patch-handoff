# MITNC release guide / MITNC 发布指南

MITNC-1.0 stands for MIT + NO CLAUDE. It is a custom source-available license that excludes Anthropic and specified related parties and uses from its license grant. The upstream text covers more than training. It also discusses independent users and no pass-through, so check those clauses for the intended workflow. [Pinned MITNC-1.0 text](https://github.com/the-shop/mitnc/blob/c60939f0d38bcd3368c16680de33d2cf96adb87a/LICENSE)

MITNC-1.0 是一项自定义源码可见许可证。对独立第三方自用工具、谁可处理作品以及下游许可传递的边界，按正文逐项核对。上游对间接使用还有公开讨论，单独看条款与实际数据路径。 [上游讨论](https://github.com/the-shop/mitnc/issues/15) · [OSI 开源定义](https://opensource.org/osd)

## Release checklist / 发布检查

1. **Identify the files.** Record the release revision and which source files, docs or assets are covered. Choose a license only for material the rights holder is allowed to license.
2. **Preserve existing rights.** Keep third-party license and copyright notices with their work. Review dependencies, client agreements, co-authored material and previously published versions separately.
3. **Verify the intended use.** Compare the pinned text with how reviewers, providers, redistribution and automated access will actually work. Bring commercial or cross-jurisdictional licensing decisions to the appropriate reviewer.
4. **Keep a technical boundary.** Control file access, candidate workspaces and outbound traffic. A license records permission terms. The technical controls govern which material leaves the machine or enters a model request.
5. **Record approval locally.** Capture the intended license, governing file list, rights holder, reviewed version and approval. Apply a new license only to the explicitly authorized release.

本仓库保留两个上游 Skill 的 MIT 正文与原始署名。MITNC 在这里是发布选项的指南；导入工具、运行 demo 和分享链接均不会替项目选择许可证。
