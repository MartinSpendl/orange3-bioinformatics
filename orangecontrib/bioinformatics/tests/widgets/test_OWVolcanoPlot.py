import unittest

import numpy as np

from Orange.data import Table, Domain, ContinuousVariable, StringVariable
from Orange.widgets.tests.base import WidgetTest

from orangecontrib.bioinformatics.utils.statistics import score_fold_change
from orangecontrib.bioinformatics.widgets.OWVolcanoPlot import OWVolcanoPlot
from orangecontrib.bioinformatics.widgets.utils.data import (
    GENE_AS_ATTRIBUTE_NAME,
    GENE_ID_COLUMN,
)


def _expression_table(X):
    n_genes, n_samples = X.shape
    attributes = []
    for i in range(n_samples):
        var = ContinuousVariable(f"sample{i}")
        var.attributes["group"] = "A" if i < n_samples // 2 else "B"
        attributes.append(var)
    domain = Domain(attributes, metas=[StringVariable("gene")])
    data = Table.from_numpy(
        domain, X, metas=np.array([[f"gene{j}"] for j in range(n_genes)])
    )
    data.attributes[GENE_AS_ATTRIBUTE_NAME] = False
    data.attributes[GENE_ID_COLUMN] = "gene"
    data.attributes["taxonomy_id"] = "9606"
    return data


class TestOWVolcanoPlot(WidgetTest):
    def setUp(self):
        super().setUp()
        self.widget = self.create_widget(OWVolcanoPlot)

    def test_negative_values_no_error(self):
        rng = np.random.default_rng(42)
        data = _expression_table(rng.normal(size=(20, 6)))
        self.send_signal(self.widget.Inputs.data, data)
        self.wait_until_finished()

        self.assertFalse(self.widget.Error.negative_values.is_shown())
        embedding = self.widget.get_embedding()
        self.assertIsNotNone(embedding)
        self.assertTrue(np.any(np.isfinite(embedding)))

    def test_positive_values_use_log_ratio(self):
        rng = np.random.default_rng(42)
        X = rng.uniform(1, 10, size=(20, 6))
        data = _expression_table(X)
        self.send_signal(self.widget.Inputs.data, data)
        self.wait_until_finished()

        self.assertFalse(self.widget.Error.negative_values.is_shown())
        embedding = self.widget.get_embedding()
        self.assertIsNotNone(embedding)

        X1 = X[:, :3]
        X2 = X[:, 3:]
        expected_fold = score_fold_change(X1, X2, axis=1, log=True)
        np.testing.assert_allclose(embedding[:, 0], expected_fold, rtol=1e-5)


class TestScoreFoldChange(unittest.TestCase):
    def test_downregulated_genes_not_nan(self):
        a = np.array([[10.0, 12.0], [1.0, 2.0]])
        b = np.array([[20.0, 24.0], [4.0, 8.0]])
        fold = score_fold_change(a, b, axis=1, log=True)
        self.assertTrue(np.all(np.isfinite(fold)))
        self.assertTrue(np.all(fold < 0))


if __name__ == "__main__":
    unittest.main()
