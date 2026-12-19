from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

import pandas as pd

from classification.postprocess import balance_class_distribution


class PostprocessTests(TestCase):
    def test_only_low_confidence_class_two_can_change(self):
        cases = [
            ([0, 0, 1, 2, 2, 2], [0, 0, 1, 2, 1, 2]),
            ([0, 0, 1, 1, 1, 2], [0, 0, 1, 1, 1, 2]),
            ([0, 0, 1, 1, 2, 2], [0, 0, 1, 1, 2, 2]),
        ]
        for labels, expected in cases:
            with self.subTest(labels=labels), TemporaryDirectory() as tmp:
                source = Path(tmp) / 'input.csv'
                output = Path(tmp) / 'adjusted.csv'
                submission = Path(tmp) / 'adjusted_submission.xlsx'
                data = pd.DataFrame({
                    'Image': range(6), 'Pterygium': labels,
                    'Confidence': [0.1, 0.8, 0.4, 0.9, 0.3, 0.7],
                })
                data.to_csv(source, index=False)
                with redirect_stdout(StringIO()):
                    result = balance_class_distribution(str(source), str(output))
                self.assertEqual(result['Pterygium'].tolist(), expected)
                self.assertEqual(output.exists(), labels != expected)
                self.assertEqual(submission.exists(), labels != expected)
                if labels != expected:
                    self.assertEqual(result.loc[4, 'Confidence'], 0.8)
                    self.assertEqual(pd.read_excel(submission)['Pterygium'].tolist(), expected)
