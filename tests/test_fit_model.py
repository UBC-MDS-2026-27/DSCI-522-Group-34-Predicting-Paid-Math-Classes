"""Tests for the model-fitting function."""

import pandas as pd
import pytest

from src.fit_model import FEATURE_COLUMNS, fit_and_select_model


def make_training_data(rows_per_class: int = 10) -> pd.DataFrame:
    """Create synthetic training data with the required project columns."""
    rows = []

    for label in ["no", "yes"]:
        for index in range(rows_per_class):
            rows.append(
                {
                    "paid_classes": label,
                    "mother_edu": index % 5,
                    "father_edu": (index + 1) % 5,
                    "mother_job": ["teacher", "services", "other"][index % 3],
                    "father_job": ["at_home", "other", "services"][index % 3],
                    "family_size": ["3 or fewer", "greater than 3"][index % 2],
                    "parent_status": ["together", "apart"][index % 2],
                    "studytime": [
                        "<2 hours",
                        "2-5 hours",
                        "5-10 hours",
                        ">10 hours",
                    ][index % 4],
                    "past_failures": index % 3,
                    "family_support": ["yes", "no"][index % 2],
                    "school": ["Gabriel Pereira", "Mousinho da Silveira"][index % 2],
                    "address": ["urban", "rural"][index % 2],
                }
            )

    return pd.DataFrame(rows)


def test_fits_selected_model_and_returns_cv_results():
    train_df = make_training_data()

    model_name, model, cv_results = fit_and_select_model(train_df)

    assert model_name in cv_results["Model"].tolist()
    assert len(cv_results) == 3
    assert len(model.predict(train_df[FEATURE_COLUMNS])) == len(train_df)


def test_same_seed_gives_same_cv_results():
    train_df = make_training_data()

    first_name, _, first_results = fit_and_select_model(train_df, seed=123)
    second_name, _, second_results = fit_and_select_model(train_df, seed=123)

    assert first_name == second_name
    pd.testing.assert_frame_equal(first_results, second_results)


def test_works_with_five_rows_per_target_class():
    train_df = make_training_data(rows_per_class=5)

    model_name, model, cv_results = fit_and_select_model(train_df)

    assert model_name
    assert model is not None
    assert len(cv_results) == 3


def test_missing_predictor_raises_clear_error():
    train_df = make_training_data().drop(columns="address")

    with pytest.raises(ValueError, match="missing required columns"):
        fit_and_select_model(train_df)
