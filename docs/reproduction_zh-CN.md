# 复现指南

[项目首页](../README_zh-CN.md) · [English](reproduction.md) · [技术方案](solution_zh-CN.md) · [实验结果](experiments_zh-CN.md) · **复现指南**

除非命令块中另有 `cd`，请从**仓库根目录**开始。脚本按当前工作目录解析相对路径，每组命令结束后都回到根目录。

<a id="setup" name="setup"></a>

## 环境

建议使用独立的 Python 3.12 环境。依赖文件选用 PyTorch 2.4.1 和 torchvision 0.19.1 的 CUDA 11.8 构建。首次训练会通过 `timm` 加载预训练主干，可事先准备缓存。预训练主干不能代替任务训练得到的权重。

```bash
python -m pip install -r requirements.txt
python -m pip check
python -c "import torch; print(torch.__version__, torch.cuda.is_available())"
python -m unittest discover -s tests -v
```

测试可在 CPU 上运行。用 `python segmentation/predict.py --help` 查看分割推理参数。分类训练脚本调用 `torch.cuda.synchronize()`，完整训练需要 CUDA。其他构建可查阅 [PyTorch 版本对照表](https://pytorch.org/get-started/previous-versions/)。

<a id="data" name="data"></a>

## 数据格式

以下编号仅示意文件组织方式。请使用已获授权的数据，不要提交图像、标签表、权重或逐样本预测。

```text
train_classification_label.xlsx
train/
  0001/0001.png
  0002/0002.png
  0002/0002_label.png
  0003/0003.png
  0003/0003_label.png
val_img/
  0101.png
test_img/
  0201.png
```

在本地建立 Excel 文件，首个工作表使用以下列名。示例只说明格式，不足以进行五折训练。

| Image | Pterygium |
|---:|---:|
| 1 | 0 |
| 2 | 1 |
| 3 | 2 |

- **Image**：唯一整数编号，文件名补足四位。预测目录下直接放以数字命名的 `.png` 文件，不按编号建子目录。
- **Pterygium**：赛题标签，`0` 正常、`1` 建议观察、`2` 建议手术。
- **掩码**：正常类自动生成空掩码。对于类别 1 和 2，须提供同编号的 `_label.png`，转为灰度后背景为零、前景非零。标注缺失时加载器会自动填入空掩码，请在训练前检查文件是否齐全。
- **划分**：`val_img/` 和 `test_img/` 只用于推理。交叉验证从 `train/` 中划分，五折分层抽样时每类至少准备五个样本。

<a id="training" name="training"></a>

## 训练

| 参数 | 分类 | 分割 |
|:--|:--|:--|
| 主干网络 | ConvNeXt V2 Base | ConvNeXt V2 Tiny |
| 输入尺寸 | 512 × 512 | 512 × 512 |
| 批量大小 | 6，梯度累积 3 步 | 16 |
| 最大轮次 / 早停耐心值 | 80 / 40 | 120 / 30 |
| 划分方法 / 随机种子 | StratifiedKFold / 42 | KFold / 42 |
| 权重折号 | `fold_1` … `fold_5` | `fold0` … `fold4` |
| 优化器 / 初始学习率 | AdamW / 0.0001 | AdamW / 0.0001 |
| 损失函数 | 软标签交叉熵 | 0.5 × Dice 损失 + 0.5 × Focal 损失 |

两套训练均采用混合精度和余弦退火热重启。分类每累积 3 个小批次更新一次，完整更新的有效批量为 18。显存不足时可先降低单批大小。分类的 `BATCH_SIZE` 和 `accumulation_steps` 在 [train.py](../classification/train.py) 中设置，分割参数通过命令行设置。

分类和分割使用同一份标签独立训练。以下命令使用复赛配置。训练初赛版时，将 `--decoder hybrid` 改为 `--decoder bilinear`。

```bash
cd classification
python train.py
cd ../segmentation
python train.py --decoder hybrid
cd ..
```

每次分割训练都会生成一个 `segmentation/checkpoints/YYYYMMDD_HHMMSS/` 目录。记录所用的分割头和目录名，推理时两者需要匹配。

<a id="inference" name="inference"></a>

## 推理

**先核对权重。** 分类 `--model_dir` 指向各次训练目录的父目录，脚本默认按名称排序选择最后一次训练，再读取该次训练下 `checkpoints/fold_N/` 的权重。优先使用 `best_score.pth`，其次是 `best.pth`。分类权重可能包含完整模型对象，仅加载可信来源的文件。

### 1. 生成分类表

```bash
cd classification
python predict.py --test_dir ../val_img --ensemble --folds 1,3 --weighted --weights 0.5,0.5
python predict.py --test_dir ../test_img --ensemble --folds 1,2,3
cd ..
```

只需运行目标数据集对应的命令。分类表 `Classification_Results_fold1-3.xlsx` 或 `Classification_Results_fold1-2-3.xlsx` 包含 `Image` 和 `Pterygium` 两列，另有带时间戳的 CSV 和 JSON。相同折号会覆盖同名表格，请核对实际加载的模型数量。分类默认启用测试时增强，`--no_tta` 可关闭。

### 2. 调整类别比例（可选）

在其他数据集上建议**跳过这一步**。如需复现竞赛方案，请将 `predictions.csv` 替换为上一步生成的 CSV 文件名。

```bash
cd classification
python postprocess.py predictions.csv --ratio 1:1:1 --output adjusted.csv
cd ..
```

该策略仅将部分低置信度的类别 2 预测调整为类别 1，不改变类别 0。目标比例适用于整批预测，不代表单张图像的概率。

- `--min-diff` 当前不生效。调整行的 `Confidence` 固定写为 `0.8`，分析置信度时请使用原始 CSV。
- 发生调整时，将下一步的 `--cls_result` 指向 `adjusted_submission.xlsx`。未发生调整时，脚本不写出文件，请使用原始分类表，避免误用上次的输出。

### 3. 生成分割掩码

按评测阶段选择一条推理命令，分别将 `PRELIM_RUN` 或 `SEMIFINAL_RUN` 替换为相应的时间戳。`--model_path` 末尾保留斜杠，脚本会在该目录下查找 `best_model_foldN.pth`。以下示例使用原始分类表。

```bash
cd segmentation
python predict.py --decoder bilinear --test_dir ../val_img --model_path checkpoints/PRELIM_RUN/ --folds 0,2 --cls_result ../classification/Classification_Results_fold1-3.xlsx --output_dir ../results/val
python predict.py --decoder hybrid --test_dir ../test_img --model_path checkpoints/SEMIFINAL_RUN/ --folds 0,2,3 --cls_result ../classification/Classification_Results_fold1-2-3.xlsx --output_dir ../results/test
cd ..
```

单折和多折推理都以平均概率 `> 0.5` 的像素为前景。脚本会跳过缺失的权重和图像，请核对实际加载的折号，并确认每个编号都生成了与原图同尺寸的 RGB PNG。
