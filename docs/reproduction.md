# Reproduction guide

[Home](../README.md) · [简体中文](reproduction_zh-CN.md) · [Method](solution.md) · [Results](experiments.md) · **Reproduction**

Run commands from the **repository root** unless a block changes directory. The scripts resolve paths relative to the working directory. Each complete block below returns to the root.

<a id="setup" name="setup"></a>

## Environment

Use a fresh Python 3.12 environment. The dependency list targets the CUDA 11.8 builds of PyTorch 2.4.1 and torchvision 0.19.1. Training requests pretrained `timm` backbones; allow the first download or prepare a compatible cache. Competition-trained models are not included.

```bash
python -m pip install -r requirements.txt
python -m pip check
python -c "import torch; print(torch.__version__, torch.cuda.is_available())"
python -m unittest discover -s tests -v
```

The tests run on CPU. Use `python segmentation/predict.py --help` to list segmentation options. Use CUDA for the training scripts: the classifier explicitly calls `torch.cuda.synchronize()`. The [PyTorch version matrix](https://pytorch.org/get-started/previous-versions/) lists matching wheels.

<a id="data" name="data"></a>

## Data contract

The example IDs are synthetic. Supply only data you are authorized to use. Never commit images, spreadsheets, weights or individual predictions.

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

Create a local Excel workbook with these exact headers on its first sheet. The example shows the schema, not a trainable dataset.

| Image | Pterygium |
|---:|---:|
| 1 | 0 |
| 2 | 1 |
| 3 | 2 |

- **Image:** unique integer ID padded to four digits in filenames. Prediction inputs are lowercase `.png` files with numeric stems, directly inside the split directory.
- **Pterygium:** `0` normal, `1` observation, `2` surgery. These are competition labels.
- **Masks:** class 0 uses an empty mask. For classes 1 and 2, provide a matching `_label.png` with zero background and nonzero foreground after grayscale conversion. Check every annotation: a missing file silently becomes an empty mask.
- **Splits:** `val_img/` and `test_img/` are inference inputs. Cross-validation splits come from `train/`. Provide at least five samples per class for five stratified folds.

<a id="training" name="training"></a>

## Training the models

| Parameter | Classifier | Segmenter |
|:--|:--|:--|
| Backbone | ConvNeXt V2 Base | ConvNeXt V2 Tiny |
| Resolution | 512 × 512 | 512 × 512 |
| Batch size | 6 × 3 accumulation steps | 16 |
| Epoch limit / patience | 80 / 40 | 120 / 30 |
| Split / seed | StratifiedKFold / 42 | KFold / 42 |
| Fold names on disk | `fold_1` … `fold_5` | `fold0` … `fold4` |
| Optimizer / initial LR | AdamW / 0.0001 | AdamW / 0.0001 |
| Loss | Soft-target cross-entropy | 0.5 Dice loss + 0.5 focal loss |

Both trainers use mixed precision and cosine warm restarts. The classifier accumulates three mini-batches per full update. If memory is limited, reduce the physical batch size first and record the change. The classifier sets `BATCH_SIZE` and `accumulation_steps` in [train.py](../classification/train.py), not on the command line.

The two models train independently on the same labels. The commands below use the semifinal configuration. For the preliminary model, replace `--decoder hybrid` with `--decoder bilinear`.

```bash
cd classification
python train.py
cd ../segmentation
python train.py --decoder hybrid
cd ..
```

Each segmentation run creates a `segmentation/checkpoints/YYYYMMDD_HHMMSS/` directory. Record the decoder and directory together; inference needs the matching pair.

<a id="inference" name="inference"></a>

## Running inference

**Check the selected weights first.** For classification, `--model_dir` is the parent of `convnext_pterygium_<timestamp>/`. The script chooses the lexicographically last run, then looks inside `checkpoints/fold_N/` for `best_score.pth` or `best.pth`. Use only trusted checkpoints; the classifier can load a serialized model object.

### 1. Classification

```bash
cd classification
python predict.py --test_dir ../val_img --ensemble --folds 1,3 --weighted --weights 0.5,0.5
python predict.py --test_dir ../test_img --ensemble --folds 1,2,3
cd ..
```

Run only the line for your split. This writes `Classification_Results_fold1-3.xlsx` or `Classification_Results_fold1-2-3.xlsx`, plus timestamped CSV and JSON files. Check the number of models actually loaded. Reusing a fold list overwrites its spreadsheet. Test-time augmentation (TTA) is on by default; `--no_tta` disables it for classification.

### 2. Optional batch adjustment

For ordinary use, **skip this step**. To reproduce the competition setup, replace `predictions.csv` with the generated CSV name and run from the classifier directory:

```bash
cd classification
python postprocess.py predictions.csv --ratio 1:1:1 --output adjusted.csv
cd ..
```

The rule can change low-confidence predictions from class 2 to class 1. Class 0 is unchanged. The ratio is a batch-level assumption, not a calibrated probability.

- `--min-diff` is unused. The adjusted CSV sets `Confidence` to `0.8` for changed rows. Use the original CSV for confidence analysis.
- If labels change, pass `adjusted_submission.xlsx` to `--cls_result`. If no labels change, the script writes no files. Use the original spreadsheet, not an older export.

### 3. Segmentation

Run the command for your split, replacing `PRELIM_RUN` or `SEMIFINAL_RUN` with the matching timestamp. Keep the trailing slash on `--model_path` so the script looks for `best_model_foldN.pth` in that directory. These examples use the unadjusted classification tables.

```bash
cd segmentation
python predict.py --decoder bilinear --test_dir ../val_img --model_path checkpoints/PRELIM_RUN/ --folds 0,2 --cls_result ../classification/Classification_Results_fold1-3.xlsx --output_dir ../results/val
python predict.py --decoder hybrid --test_dir ../test_img --model_path checkpoints/SEMIFINAL_RUN/ --folds 0,2,3 --cls_result ../classification/Classification_Results_fold1-2-3.xlsx --output_dir ../results/test
cd ..
```

For one or more folds, a pixel is foreground if its mean probability is `> 0.5`. Missing checkpoints and images are skipped. Check which folds loaded and verify that each ID has one RGB PNG at the original resolution.
