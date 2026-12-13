"""Unit tests for evaluate_model."""

import pandas as pd
import pytest
from sklearn.metrics import accuracy_score

from src.evaluate_model import evaluate_model
from src.fit_model import FEATURE_COLUMNS


class MockModel:
    """A simple model that returns predefined predictions."""

    def __init__(self, predictions):
        self.predictions = predictions

    def predict(self, X):
        return self.predictions


def make_data(labels):
    """Create a small dataset for evaluation tests."""
    data = {column: [0] * len(labels) for column in FEATURE_COLUMNS}
    data["paid_classes"] = labels
    return pd.DataFrame(data)


# Normal case 1: Perfect predictions.
def test_perfect_predictions():
    train_df = make_data(["no", "no", "yes"])
    test_df = make_data(["no", "yes", "no", "yes"])

    model = MockModel(["no", "yes", "no", "yes"])

    results, confusion = evaluate_model(
        model, "Mock model", train_df, test_df
    )

    assert results.shape == (2, 5)
    assert results.iloc[0]["Model"] == "Mock model"
    assert results.iloc[0]["Accuracy"] == pytest.approx(1.0)
    assert results.iloc[0]["Precision (yes)"] == pytest.approx(1.0)
    assert results.iloc[0]["Recall (yes)"] == pytest.approx(1.0)
    assert results.iloc[0]["F1 (yes)"] == pytest.approx(1.0)

    assert confusion.values.tolist() == [[2, 0], [0, 2]]


# Normal case 2: Mixed correct and incorrect predictions.
def test_mixed_predictions():
    train_df = make_data(["no", "no", "yes"])
    test_df = make_data(["no", "no", "yes", "yes"])

    model = MockModel(["no", "yes", "yes", "yes"])

    results, confusion = evaluate_model(
        model, "Mock model", train_df, test_df
    )

    assert results.iloc[0]["Accuracy"] == pytest.approx(0.75)
    assert results.iloc[0]["Precision (yes)"] == pytest.approx(2 / 3)
    assert results.iloc[0]["Recall (yes)"] == pytest.approx(1.0)
    assert results.iloc[0]["F1 (yes)"] == pytest.approx(0.8)

    assert results.iloc[1]["Model"] == "Majority-class baseline"
    assert results.iloc[1]["Accuracy"] == pytest.approx(0.5)

    assert confusion.values.tolist() == [[1, 1], [0, 2]]


# Edge case: No positive predictions.
def test_no_positive_predictions():
    train_df = make_data(["no", "no", "yes"])
    test_df = make_data(["no", "yes", "no", "yes"])

    model = MockModel(["no", "no", "no", "no"])

    results, confusion = evaluate_model(
        model, "Mock model", train_df, test_df
    )

    assert results.iloc[0]["Accuracy"] == pytest.approx(0.5)
    assert results.iloc[0]["Precision (yes)"] == 0
    assert results.iloc[0]["Recall (yes)"] == 0
    assert results.iloc[0]["F1 (yes)"] == 0

    assert confusion.values.tolist() == [[2, 0], [2, 0]]


# Error case: Empty test dataset.
def test_empty_test_data():
    train_df = make_data(["no", "no", "yes"])
    test_df = make_data([])

    model = MockModel([])

    with pytest.raises(ValueError):
        evaluate_model(model, "Mock model", train_df, test_df)
