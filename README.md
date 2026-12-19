<h1 align="center">Pterygium Classification and Segmentation</h1>

<p align="center">
  <a href="docs/reproduction.md#setup"><img src="https://img.shields.io/badge/Python-3.12-23558f" alt="Python 3.12"></a>
  <a href="requirements.txt"><img src="https://img.shields.io/badge/PyTorch-2.4.1-23558f" alt="PyTorch 2.4.1"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-AGPL--3.0--only-007563" alt="AGPL-3.0-only"></a>
</p>

<p align="center"><b>English</b> · <a href="README_zh-CN.md">简体中文</a> · <a href="docs/solution.md">Method</a> · <a href="docs/experiments.md">Results</a> · <a href="docs/reproduction.md">Reproduction</a></p>

Two independently trained ConvNeXt V2 models process the same slit-lamp image. One predicts the **class** (normal, observation or surgery). The other **segments the pterygium**.

<p align="center">
  <a href="assets/architecture.svg">
    <picture>
      <source media="(max-width: 680px)" srcset="assets/architecture-compact.svg">
      <img src="assets/architecture.svg" width="100%" alt="Semifinal architecture: ConvNeXt V2 Base predicts the class. ConvNeXt V2 Tiny decodes the mask with four transposed convolutions and bilinear upsampling.">
    </picture>
  </a>
</p>

A *normal* prediction from the [classifier](classification/convnextv2.py) produces an empty mask. For *observation* or *surgery*, the mask predicted by the [segmenter](segmentation/convnextv2.py) is restored to the original image size.

## Competition results

2025 Pterygium Segmentation and Diagnosis Challenge: **4th in the preliminary round and 2nd in the semifinal**.

| Round | Macro F1 ↑ | Dice ↑ | HD ↓ |
|:--|--:|--:|--:|
| Semifinal | **0.9467** | **0.9487** | **114.8112** |

Both segmenters use ConvNeXt V2 Tiny. The preliminary decoder resized a 16 × 16 prediction directly to 512 × 512. The semifinal decoder uses four transposed convolutions to reach 256 × 256, followed by 2× bilinear upsampling.

[Classification results by fold](docs/experiments.md#classification-folds) · [Decoder comparison](docs/experiments.md#decoders) · [Inference and ensembling](docs/solution.md#ensemble)

## Quick start

From the repository root, install the dependencies in a Python 3.12 environment and run the tests. Synthetic inputs exercise classification post-processing, both decoders and mask generation without competition data or trained weights.

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

1. [Prepare the data](docs/reproduction.md#data). Match slit-lamp images, class labels and masks by image ID.
2. [Train the models](docs/reproduction.md#training). Train the two models independently. Segmentation defaults to `bilinear` (preliminary). Use `--decoder hybrid` for the semifinal model.
3. [Run inference](docs/reproduction.md#inference). Generate the classification spreadsheet, then export RGB masks at the original resolution.

> **Data and weights:** Competition data are restricted to noncommercial academic research and may not be redistributed. The repository does not include the data, trained checkpoints or individual predictions. Use a dataset you have permission to process.

## FAQ

<details>
<summary><b>Can the segmenter train without a classifier?</b></summary>

Yes. The data loader reads the ground-truth labels and creates an empty mask for each normal image. Only the [inference script](segmentation/predict.py) needs the classifier’s output spreadsheet.

</details>

<details>
<summary><b>Does a new dataset need a class adjustment?</b></summary>

Usually not. The [competition post-processing script](classification/postprocess.py) assumes known class proportions. Use the unadjusted predictions when the distribution is unknown.

</details>

## Contributing

If you run into problems reproducing the results or have an idea for an experiment, [open an issue](https://github.com/miouluo/pterygium-classification-segmentation/issues). Pull requests with code improvements, documentation fixes, or controlled experiments are welcome.

Please use synthetic examples in bug reports, not real eye images.

[Contribution guide](CONTRIBUTING.md) · [Future experiments](docs/solution.md#next)

## Citation and license

Please cite the software using [CITATION.cff](CITATION.cff) and include the Git commit you evaluated. Thanks to the organizers of the 10th National College Student Biomedical Engineering Innovation Design Competition and Shenzhen Eye Hospital for supporting the challenge and providing the data. This implementation builds on [ConvNeXt V2](https://arxiv.org/abs/2301.00808) and [timm](https://github.com/huggingface/pytorch-image-models).

Original code is licensed under [AGPL-3.0-only](LICENSE). This license does not grant rights to the competition data. Third-party software and pretrained weights retain their own terms.

For research use. Challenge labels are not clinical diagnoses or treatment recommendations.
