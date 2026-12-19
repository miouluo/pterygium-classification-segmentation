# Pterygium classification and segmentation: technical overview

[Home](../README.md) · [简体中文](solution_zh-CN.md) · **Method** · [Results](experiments.md) · [Reproduction](reproduction.md)

Both rounds used the same backbones. The semifinal introduced four transposed convolutions to recover spatial detail and added one fold to each ensemble.

## Training and inference

The challenge dataset contains 900 slit-lamp images: 450 for training, 150 for development and 300 for testing. The training set has 150 images per class. The 300 images with pterygium have manually annotated lesion masks. The [data loader](../segmentation/dataset.py) generates empty masks for the 150 normal images.

Both branches used mixed precision and full images resized to 512 × 512. Because of GPU memory constraints during training, both segmentation models used ConvNeXt V2 Tiny rather than Base as the backbone.

| Setting | Classification | Segmentation |
|:--|:--|:--|
| Backbone | ConvNeXt V2 Base | ConvNeXt V2 Tiny |
| Training | 6 images per batch, 3 accumulation steps | 16 images per batch |
| Split | Stratified five-fold, numbered from 1 | Five-fold, numbered from 0 |
| Checkpoint | Highest sum of accuracy, macro precision and macro F1 | Highest mean batch score based on Dice and HD95 |

The two branches used different data splits, so fold numbers do not correspond. At inference, the [segmentation script](../segmentation/predict.py) uses the image ID to look up the class predicted by the [classification script](../classification/predict.py). Confusing observation with surgery leaves the mask intact. Predicting normal instead clears the mask, even when the segmenter found the lesion.

The classifier applies LayerNorm, a 3 × 3 convolution, GELU and GRN to the final feature map. Global average pooling yields a 1024-dimensional vector. The segmentation projection uses the same four operations without pooling. Its 3 × 3 convolution reduces the channel count from 768 to 256 and preserves the 16 × 16 spatial grid.

<a id="ensemble" name="ensemble"></a>

## Inference and ensembling

| Setting | Preliminary | Semifinal |
|:--|:--|:--|
| Classification folds | 1, 3 | 1, 2, 3 |
| Segmentation folds | 0, 2 | 0, 2, 3 |
| Decoder | Direct bilinear resize | Four transposed convolutions and a bilinear resize |

**Classification ensemble.** Each fold averaged logits across the original image, horizontal and vertical flips, and a 90° rotation. The ensemble averaged the fold logits with equal weights before applying softmax.

**Segmentation ensemble.** Each fold reversed the horizontal and vertical flips on the output maps, averaged the aligned logits with the original view, then applied sigmoid. The ensemble averaged the fold probabilities, kept pixels with probability above 0.5 and restored the mask to the original resolution using nearest-neighbor interpolation. The exported RGB mask encodes the lesion as `(128, 0, 0)` and the background as `(0, 0, 0)`.

**Class adjustment.** Known class proportions in the semifinal guided the reassignment of two low-confidence predictions from class 2 to class 1. Neither mask changed. Use the unadjusted predictions when the class distribution is unknown.

## Decoder comparison

[Both decoders](../segmentation/convnextv2.py) start from a 16 × 16 feature map. The preliminary model (`bilinear`) resized the single-channel prediction directly to 512 × 512. The semifinal model (`hybrid`) used four transposed convolutions to reach 256 × 256, then resized the result to 512 × 512.

In [local validation](experiments.md#segmentation-folds), hybrid upsampling scored higher on folds 0 and 2 but lower on fold 1. The evaluation set and ensemble also changed between rounds, so the improvement in rank cannot be attributed to the decoder alone.

<a id="next" name="next"></a>

## Future experiments

These proposals were not part of the competition entry. Keep the data split fixed, disable random augmentation during validation and [vary one factor at a time](experiments.md#ablation).

### Segmentation: preserving lesion boundaries

1. **Separate image and mask transforms.** The current [data loader](../segmentation/dataset.py) blurs both images and masks. Try blurring only the image and using nearest-neighbor interpolation for the mask, while keeping crops and rotations aligned.
2. **[Progressive boundary supervision](https://doi.org/10.1007/s10792-026-04243-z).** Keep the Dice and focal losses. For images with lesions, gradually increase the weight of the [boundary loss](https://proceedings.mlr.press/v102/kervadec19a.html) and compare per-image Dice and HD95.
3. **Fuse features across scales.** Feed earlier backbone features into the upsampling stages and compare standard skip connections with the nested paths in [U-Net++](https://arxiv.org/abs/1807.10165). Separately, use a coarse mask to crop the lesion from the original image and refine its contour at higher resolution.

### Classification: pretraining and ensembling

Keep the [Vision Transformer (ViT)](https://arxiv.org/abs/2010.11929) architecture and classification head fixed to compare supervised pretraining with [DINO](https://arxiv.org/abs/2104.14294) self-supervised pretraining. For [stacking](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.StackingClassifier.html), train a second-level classifier on out-of-fold predictions from the training set. Compare its macro F1 with equal averaging on a held-out validation set.
