# Contributing · 参与贡献

[English overview](README.md) · [中文首页](README_zh-CN.md) · [Ablation design](docs/experiments.md#ablation) · [消融实验设计](docs/experiments_zh-CN.md#ablation)

## Start with a reproducible question · 从可复现的问题开始

Open a GitHub issue with the commit, Python and PyTorch versions, exact command, expected result and observed result. Use generated inputs to illustrate failures. Remove personal paths and identifiers from logs.

请在 GitHub Issue 中写明提交版本、Python 和 PyTorch 版本、执行命令、预期结果及实际结果。使用合成输入复现问题，并删去日志中的个人路径和身份标识。

Good first contributions include deterministic validation transforms or paired TTA results using the same checkpoints. Discuss changes to historical behavior before implementing them.

适合入手的任务包括：固定验证集的数据变换，或使用同一组权重比较分类 TTA 的效果。涉及历史推理行为的改动请先讨论。

## Pull requests · 提交改动

1. Branch from the current default branch. Keep each change focused. / 从默认分支建立工作分支，一次只解决一个问题。
2. Explain the change and provide the local commands used to verify it. Add a synthetic test for behavior changes. / 说明改动动机和本地验证命令；修改行为时补充合成数据测试。
3. For experimental claims, report split protocol, seed, folds, metric definition, baseline and aggregate results. Separate model changes from post-processing. / 实验请列出划分方式、随机种子、折号、指标定义、基线及汇总结果，并区分模型与后处理的影响。
4. Update both README files when a command or public result changes. / 公开命令或结果变化时同步更新双语首页。

```bash
python -m unittest discover -s tests -v
git diff --check
```

**Before sharing:** inspect the file list. Do not attach competition data, identifiers, screenshots of real samples, trained weights or patient-level outputs to issues, commits or pull requests. Only submit material you are entitled to contribute under [AGPL-3.0-only](LICENSE); identify any third-party material and its terms.

**发布前请核对文件清单。** 不要在 Issue、提交或 PR 中附带竞赛数据、身份标识、真实样本截图、训练权重或逐患者结果。请确保你有权按 [AGPL-3.0-only](LICENSE) 提交相关内容，并注明第三方材料的来源与条款。
