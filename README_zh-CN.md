<h1 align="center">翼状胬肉分类与分割</h1>

<p align="center">
  <a href="docs/reproduction_zh-CN.md#setup"><img src="https://img.shields.io/badge/Python-3.12-23558f" alt="Python 3.12"></a>
  <a href="requirements.txt"><img src="https://img.shields.io/badge/PyTorch-2.4.1-23558f" alt="PyTorch 2.4.1"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-AGPL--3.0--only-007563" alt="AGPL-3.0-only"></a>
</p>

<p align="center"><a href="README.md">English</a> · <b>简体中文</b> · <a href="docs/solution_zh-CN.md">技术方案</a> · <a href="docs/experiments_zh-CN.md">实验结果</a> · <a href="docs/reproduction_zh-CN.md">复现指南</a></p>

基于 ConvNeXt V2 的翼状胬肉分类与分割方案。两个模型独立训练，分别对裂隙灯图像进行**三分类**和**病灶区域分割**。

<p align="center">
  <a href="assets/architecture.svg">
    <picture>
      <source media="(max-width: 680px)" srcset="assets/architecture-compact.svg">
      <img src="assets/architecture.svg" width="100%" alt="复赛模型结构：ConvNeXt V2 Base 预测类别，ConvNeXt V2 Tiny 通过四级转置卷积和双线性插值生成分割掩码。">
    </picture>
  </a>
</p>

[分类模型](classification/convnextv2.py)预测为“正常”时，输出全黑掩码；预测为“建议观察”或“建议手术”时，保留[分割模型](segmentation/convnextv2.py)预测的病灶区域。

## 竞赛成绩

2025 年眼球翼状胬肉分割与诊断挑战赛：**初赛第 4 名，复赛第 2 名**。

| 评测阶段 | Macro F1 ↑ | Dice ↑ | HD ↓ |
|:--|--:|--:|--:|
| 复赛 | **0.9467** | **0.9487** | **114.8112** |

两版分割模型均采用 ConvNeXt V2 Tiny。初赛将 16 × 16 的预测图直接插值到 512 × 512；复赛先用四级转置卷积上采样至 256 × 256，再用双线性插值放大两倍。

[分类验证结果](docs/experiments_zh-CN.md#classification-folds) · [分割头对比](docs/experiments_zh-CN.md#decoders) · [推理与模型集成](docs/solution_zh-CN.md#ensemble)

## 快速开始

在 Python 3.12 环境中，从仓库根目录安装依赖并运行测试。测试使用合成数据，覆盖分类后处理、两种分割头和掩码生成，无需竞赛数据或训练权重。

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

1. [准备数据](docs/reproduction_zh-CN.md#data)：按图像编号匹配裂隙灯图像、分类标签和病灶掩码。
2. [训练模型](docs/reproduction_zh-CN.md#training)：两个模型独立训练。分割默认使用初赛版 `bilinear`，复赛版指定 `--decoder hybrid`。
3. [运行推理](docs/reproduction_zh-CN.md#inference)：先生成分类结果表，再导出与原图同尺寸的 RGB 掩码。

> **数据与权重**：竞赛数据仅限非商业科研或学术用途，不得再分发。仓库不提供竞赛数据、训练权重或逐图预测。请使用已获授权的数据。

## 常见问题

<details>
<summary>能否单独训练分割模型？</summary>

可以。分割训练直接读取类别标签，为正常图像生成全黑掩码。只有[推理脚本](segmentation/predict.py)需要分类预测表。

</details>

<details>
<summary>在其他数据集上需要调整类别比例吗？</summary>

通常不需要。[竞赛后处理脚本](classification/postprocess.py)依赖已知的类别比例。新数据的类别分布未知时，请直接使用分类器的原始预测。

</details>

## 参与贡献

欢迎在 [Issues](https://github.com/miouluo/pterygium-classification-segmentation/issues) 中反馈复现问题、讨论实验思路，也欢迎提交 Pull Request 改进代码、完善文档或补充对照实验。

报告问题时请使用合成样例，不要上传真实眼部图像。

[贡献指南](CONTRIBUTING.md) · [后续优化方向](docs/solution_zh-CN.md#next)

## 引用与许可

如需引用，请使用 [CITATION.cff](CITATION.cff) 并注明代码版本。原创代码采用 [AGPL-3.0-only](LICENSE) 许可，不包含竞赛数据使用权。第三方软件及预训练权重遵循各自的许可条款。

感谢第十届全国大学生生物医学工程创新设计竞赛组委会和深圳市眼科医院提供研究支持与数据。模型基于 [ConvNeXt V2](https://arxiv.org/abs/2301.00808) 和 [timm](https://github.com/huggingface/pytorch-image-models) 构建。

本项目仅供研究，赛题标签不构成临床诊断或治疗建议。
