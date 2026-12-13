"""Evaluate a fitted classifier on held-out student data."""

import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)

from src.fit_model import FEATURE_COLUMNS


def evaluate_model(best_model, best_model_name, train_df, test_df):
    """Evaluate a fitted classifier against a majority-class baseline.

    Parameters
    ----------
    best_model : estimator
        A fitted classifier with a predict method.
    best_model_name : str
        Name of the fitted classifier.
    train_df : pandas.DataFrame
        Training data used to determine the majority class.
        Must contain the paid_classes column.
    test_df : pandas.DataFrame
        Held-out test data containing the required feature
        columns and the paid_classes column.

    Returns
    -------
    test_results : pandas.DataFrame
        Accuracy, precision, recall, and F1 scores for the
        fitted classifier and the majority-class baseline.
        The positive class is "yes".
    confusion : pandas.DataFrame
        A 2-by-2 confusion matrix for the fitted classifier,
        with actual outcomes as rows and predicted outcomes
        as columns, ordered as "no" and "yes".

    Raises
    ------
    ValueError
        If the training or test dataset is empty.
    """
    if train_df.empty or test_df.empty:
        raise ValueError("Training and test datasets must not be empty.")

    y_train = train_df["paid_classes"].astype(str)
    y_test = test_df["paid_classes"].astype(str)

    test_predictions = best_model.predict(test_df[FEATURE_COLUMNS])

    majority_class = y_train.mode().iloc[0]
    baseline_predictions = [majority_class] * len(y_test)

    test_rows = []

    for model_name, predictions in [
        (best_model_name, test_predictions),
        ("Majority-class baseline", baseline_predictions),
    ]:
        test_rows.append(
            {
                "Model": model_name,
                "Accuracy": accuracy_score(y_test, predictions),
                "Precision (yes)": precision_score(
                    y_test,
                    predictions,
                    pos_label="yes",
                    zero_division=0,
                ),
                "Recall (yes)": recall_score(
                    y_test,
                    predictions,
                    pos_label="yes",
                    zero_division=0,
                ),
                "F1 (yes)": f1_score(
                    y_test,
                    predictions,
                    pos_label="yes",
                    zero_division=0,
                ),
            }
        )

    test_results = pd.DataFrame(test_rows)

    cm = confusion_matrix(
        y_test, test_predictions, labels=["no", "yes"]
    )

    confusion = pd.DataFrame(
        cm,
        index=pd.Index(["no", "yes"], name="Actual"),
        columns=pd.Index(["no", "yes"], name="Predicted"),
    )

    return test_results, confusion
