# Experiments

[Home](../README.md) · [简体中文](experiments_zh-CN.md) · [Method](solution.md) · **Results** · [Reproduction](reproduction.md)

## Semifinal results

The semifinal test set contains 300 slit-lamp images, 100 per class.

| Accuracy ↑ | Macro precision ↑ | Macro F1 ↑ | Classification score ↑ | Dice ↑ | HD ↓ | HD score ↑ |
|--:|--:|--:|--:|--:|--:|--:|
| 0.9467 | 0.9467 | 0.9467 | 2.8401 | 0.9487 | 114.8112 | 0.6524 |

<a id="classification-folds" name="classification-folds"></a>

## Classification results by fold

For a 512 × 512 input, ConvNeXt V2 Base produces a 16 × 16 × 1024 feature map. The enhancement block preserves the spatial resolution. Global average pooling reduces the map to a 1024-dimensional vector for the three-class head.

[Model](../classification/convnextv2.py) · [Training](../classification/train.py) · [Inference](../classification/predict.py)

Training used stratified five-fold cross-validation. The semifinal ensemble used folds 1, 2 and 3. Each row shows the epoch that maximized `accuracy + macro precision + macro F1` for that fold. The mean is the arithmetic average across these three folds, not the ensemble score.

| Fold | Epoch | Accuracy | Macro precision | Macro F1 | Score |
|:--|--:|--:|--:|--:|--:|
| 1 | 55 | 0.9667 | 0.9697 | 0.9666 | 2.9029 |
| 2 | 63 | 0.9222 | 0.9269 | 0.9209 | 2.7700 |
| 3 | 48 | 0.9556 | 0.9568 | 0.9555 | 2.8679 |
| Mean | — | 0.9481 | 0.9511 | 0.9477 | 2.8469 |

The inference wrapper averages logits from the original input, horizontal and vertical flips, and a 90° rotation. The preliminary ensemble averaged folds 1 and 3. The semifinal ensemble averaged folds 1, 2 and 3.

<a id="decoders" name="decoders"></a>

## Decoder comparison

[Both decoders](../segmentation/convnextv2.py) use a ConvNeXt V2 Tiny backbone. At 512 × 512, the backbone returns a 16 × 16 feature map with 768 channels. The projection block reduces it to 256 channels. The heads differ after GRN:

| Round | Decoder | Path to output | Inference folds |
|:--|:--|:--|:--|
| Preliminary | `--decoder bilinear` | 1×1 convolution → bilinear resize ×32 | 0, 2 |
| Semifinal | `--decoder hybrid` | 4 transposed convolutions ×2 each → bilinear resize ×2 | 0, 2, 3 |

<a id="segmentation-folds" name="segmentation-folds"></a>

### Segmentation results by fold

For each decoder and fold, the table shows Dice and HD95 at the epoch with the highest validation score. Epochs start at 1. Metrics are averaged over batches, not individual images. Validation HD95 is not directly comparable to the semifinal HD.

| Decoder | Fold | Epoch | Dice ↑ | HD95 ↓ | Local score ↑ |
|:--|--:|--:|--:|--:|--:|
| Bilinear | 0 | 92 | 0.9179 | 1.5000 | 5.2551 |
| Bilinear | 1 | 85 | 0.9270 | 1.5393 | 5.1541 |
| Bilinear | 2 | 49 | 0.9346 | 1.1667 | 5.3216 |
| Hybrid | 0 | 95 | 0.9219 | 1.7060 | 5.3420 |
| Hybrid | 1 | 70 | 0.9281 | 1.5000 | 5.0623 |
| Hybrid | 2 | 59 | 0.9317 | 1.0000 | 5.5600 |
| Hybrid | 3 | 110 | 0.9397 | 0.8333 | 5.6753 |

The hybrid decoder scored higher on folds 0 and 2 but lower on fold 1. Fold 2 illustrates the trade-off: Dice fell from 0.9346 to 0.9317, while HD95 improved from 1.1667 to 1.0000.

[Training metric](../segmentation/train.py): each batch contributes `4 × Dice + 3 × (1 / (1 + HD95))`; the distance term is zero when HD95 computation fails. Average these **batch scores**, not the aggregate HD95 transformed afterward. In the original setup, training and validation samplers share an augmented dataset. Repeated validation can therefore vary.

<a id="ablation" name="ablation"></a>

## Post-processing and ablation design

**Batch adjustment.** The [post-processing script](../classification/postprocess.py) changed two semifinal predictions from class 2 to class 1. Only class 0 clears a mask, so neither change affected the segmentation output.

**Proposed ablations.** The two competition runs differed in more than the decoder. To isolate each change in [future experiments](solution.md#next), keep the data split, seed, preprocessing, evaluation set and checkpoint selection fixed, and use deterministic validation transforms.

| Variable | Hold fixed | Compare |
|:--|:--|:--|
| Classifier TTA | Folds and weights | Default vs `--no_tta` |
| Decoder | Folds, initialization protocol and budget | Bilinear vs hybrid |
| Output gating | Probability maps and threshold | Before vs after clearing class 0 masks |

Share aggregate metrics only. Do not publish patient-level examples, raw logs or prediction files.
