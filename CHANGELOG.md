# Changelog · 更新记录

## Unreleased · 待发布

- Add ConvNeXt V2 classification and segmentation training and inference scripts. / 提供 ConvNeXt V2 分类与分割的训练和推理脚本。
- Select the preliminary or semifinal segmentation head with `--decoder bilinear` or `--decoder hybrid`. / 通过 `--decoder bilinear` 或 `--decoder hybrid` 选择初赛或复赛分割头。
- Apply the same `> 0.5` threshold to single-fold and ensemble predictions. / 修正单折掩码的二值化逻辑，统一使用与多折推理相同的 `> 0.5` 阈值。
- Add synthetic tests, bilingual guides and fold-level results. / 新增合成数据测试、双语指南和分折实验结果。
