from unittest import TestCase
from unittest.mock import patch

import numpy as np
import torch

from segmentation.convnextv2 import ConvNeXtSegmentation
from segmentation.predict import create_segmentation_image, ensemble_predictions


class DecoderTests(TestCase):
    @patch('segmentation.convnextv2.create_model')
    def test_decoder_shapes_and_checkpoint_keys(self, create_model):
        features = torch.randn(1, 768, 2, 3)
        create_model.return_value.forward_features.return_value = features
        image = torch.zeros(1, 3, 64, 96)
        for decoder, shape, key in [('bilinear', (2, 3), 4), ('hybrid', (32, 48), 10)]:
            with self.subTest(decoder=decoder), torch.inference_mode():
                model = ConvNeXtSegmentation(pretrained=False, decoder=decoder).eval()
                self.assertEqual(model.seg_head(features).shape, (1, 1, *shape))
                self.assertIn(f'seg_head.{key}.weight', model.state_dict())
                self.assertEqual(model(image).shape, (1, 1, 64, 96))

    def test_unknown_decoder_fails_before_loading_weights(self):
        with patch('segmentation.convnextv2.create_model') as create_model:
            with self.assertRaisesRegex(ValueError, 'decoder'):
                ConvNeXtSegmentation(pretrained=False, decoder='unknown')
            create_model.assert_not_called()


class MaskTests(TestCase):
    def test_threshold_is_strict_for_one_or_more_folds(self):
        probabilities = np.array([[0.01, 0.2], [0.5, 0.95]], dtype=np.float32)
        for folds in (1, 2, 3):
            with self.subTest(folds=folds):
                masks = ensemble_predictions([{'sample': probabilities}] * folds)
                mask = masks['sample']
                np.testing.assert_array_equal(mask, [[0, 0], [0, 1]])
                self.assertEqual(mask.dtype, np.uint8)
                rgb = create_segmentation_image(mask, (6, 4))
                expected = np.zeros((4, 6, 3), dtype=np.uint8)
                expected[2:, 3:, 0] = 128
                np.testing.assert_array_equal(rgb, expected)

    def test_average_probabilities_before_thresholding(self):
        first = {'sample': np.array([[0.4, 0.1]])}
        second = {'sample': np.array([[0.9, 0.6]])}
        result = ensemble_predictions([first, second])
        np.testing.assert_array_equal(result['sample'], [[1, 0]])

    def test_empty_ensemble_is_rejected(self):
        with self.assertRaises(ValueError):
            ensemble_predictions([])
