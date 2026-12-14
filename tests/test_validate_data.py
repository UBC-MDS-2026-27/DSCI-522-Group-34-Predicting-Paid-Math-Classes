"""Tests for the data validation functions."""

import numpy as np
import pandas as pd
import pytest

from scripts.clean_split_data import CATEGORY_LEVELS, RAW_COLUMNS, VALUE_RANGES
from src.validate_data import validate_raw_data, validate_train_features


def repeat(values, n_rows):
    """Repeat values in order until there are n_rows of them."""
    return [values[i % len(values)] for i in range(n_rows)]


def make_raw_data(n_rows=10):
    """Create valid raw data with the 33 columns of student-mat.csv."""
    data = {column: repeat(["x"], n_rows) for column in RAW_COLUMNS}
    data.update(
        {
            "paid": repeat(["yes", "no"], n_rows),
            "Medu": repeat([0, 1, 2, 3, 4], n_rows),
            "Fedu": repeat([4, 3, 2, 1, 0], n_rows),
            "studytime": repeat([1, 2, 3, 4], n_rows),
            "failures": repeat([0, 1, 2], n_rows),
            "Mjob": repeat(["teacher", "health", "services"], n_rows),
            "Fjob": repeat(["at_home", "other"], n_rows),
            "famsize": repeat(["LE3", "GT3"], n_rows),
            "Pstatus": repeat(["T", "A"], n_rows),
            "famsup": repeat(["yes", "no", "no"], n_rows),
            "school": repeat(["GP", "MS"], n_rows),
            "address": repeat(["U", "R", "U"], n_rows),
            # a different value in every row, so no two rows are duplicates
            "absences": list(range(n_rows)),
        }
    )
    return pd.DataFrame(data, columns=RAW_COLUMNS)


def make_train_data(n_rows=200, seed=522):
    """Create training data where the features are random and unrelated."""
    rng = np.random.default_rng(seed)
    return pd.DataFrame(
        {
            "paid_classes": rng.choice(["yes", "no"], n_rows),
            "mother_edu": rng.integers(0, 5, n_rows),
            "school": rng.choice(["Gabriel Pereira", "Mousinho da Silveira"], n_rows),
            "address": rng.choice(["urban", "rural"], n_rows),
            "studytime": rng.choice(["<2 hours", "2-5 hours", "5-10 hours"], n_rows),
        }
    )


SCHEMA = (RAW_COLUMNS, VALUE_RANGES, CATEGORY_LEVELS)
TARGET = "paid_classes"
FEATURES = ["mother_edu", "school", "address", "studytime"]


# validate_raw_data -----------------------------------------------------------


# Normal case 1: valid data is returned unchanged
def test_validate_raw_data_returns_valid_data():
    raw_data = make_raw_data()
    result = validate_raw_data(raw_data, *SCHEMA)
    pd.testing.assert_frame_equal(result, make_raw_data())


# Normal case 2: an unbalanced target that is still above 20% passes
def test_validate_raw_data_unbalanced_target_passes():
    raw_data = make_raw_data()
    raw_data["paid"] = ["yes"] * 3 + ["no"] * 7
    pd.testing.assert_frame_equal(validate_raw_data(raw_data, *SCHEMA), raw_data)


# Edge case: a class with exactly 20% of the rows is on the limit and passes
def test_validate_raw_data_class_share_at_limit():
    raw_data = make_raw_data()
    raw_data["paid"] = ["yes"] * 2 + ["no"] * 8
    pd.testing.assert_frame_equal(validate_raw_data(raw_data, *SCHEMA), raw_data)


# Edge case: values on both ends of the documented ranges pass
def test_validate_raw_data_values_at_range_limits():
    raw_data = make_raw_data()
    raw_data["failures"] = repeat([0, 4], 10)
    raw_data["studytime"] = repeat([1, 4], 10)
    pd.testing.assert_frame_equal(validate_raw_data(raw_data, *SCHEMA), raw_data)


# Error case: the input is not a DataFrame
def test_validate_raw_data_not_a_dataframe():
    with pytest.raises(TypeError, match="must be a pandas DataFrame"):
        validate_raw_data([1, 2, 3], *SCHEMA)


# Error case: a column is missing
def test_validate_raw_data_missing_column():
    raw_data = make_raw_data().drop(columns="Medu")
    with pytest.raises(ValueError, match="columns are not the expected ones"):
        validate_raw_data(raw_data, *SCHEMA)


# Error case: an empty row
def test_validate_raw_data_empty_row():
    raw_data = make_raw_data()
    raw_data.loc[3] = np.nan
    with pytest.raises(ValueError, match="Empty rows found"):
        validate_raw_data(raw_data, *SCHEMA)


# Error case: the same student appears twice
def test_validate_raw_data_duplicate_row():
    raw_data = make_raw_data()
    raw_data = pd.concat([raw_data, raw_data.iloc[[0]]], ignore_index=True)
    with pytest.raises(ValueError, match="Duplicate rows found"):
        validate_raw_data(raw_data, *SCHEMA)


# Error cases: a missing value, a wrong type, an outlier and an unknown level
@pytest.mark.parametrize(
    "column, bad_value",
    [
        ("Mjob", None),
        ("Medu", "four"),
        ("failures", 9),
        ("school", "XX"),
    ],
)
def test_validate_raw_data_bad_values(column, bad_value):
    raw_data = make_raw_data()
    raw_data[column] = raw_data[column].astype(object)
    raw_data.loc[0, column] = bad_value
    with pytest.raises(ValueError, match="failed validation"):
        validate_raw_data(raw_data, *SCHEMA)


# Error case: a class has less than 20% of the rows
def test_validate_raw_data_unbalanced_target():
    raw_data = make_raw_data()
    raw_data["paid"] = ["yes"] + ["no"] * 9
    with pytest.raises(ValueError, match="less than 20%"):
        validate_raw_data(raw_data, *SCHEMA)


# validate_train_features -----------------------------------------------------


# Normal case 1: unrelated features pass and the data is returned unchanged
def test_validate_train_features_returns_valid_data():
    train_data = make_train_data()
    result = validate_train_features(train_data, TARGET, FEATURES)
    pd.testing.assert_frame_equal(result, make_train_data())


# Normal case 2: a different positive class gives the same result
def test_validate_train_features_other_positive_class():
    train_data = make_train_data()
    result = validate_train_features(train_data, TARGET, FEATURES, positive_class="no")
    pd.testing.assert_frame_equal(result, train_data)


# Edge case: the levels of one binary feature are perfectly correlated with
# each other, but they belong to the same feature, so they are not flagged
def test_validate_train_features_single_binary_feature():
    train_data = make_train_data()
    result = validate_train_features(train_data, TARGET, ["address"])
    pd.testing.assert_frame_equal(result, train_data)


# Error case: the input is not a DataFrame
def test_validate_train_features_not_a_dataframe():
    with pytest.raises(TypeError, match="must be a pandas DataFrame"):
        validate_train_features("train.csv", TARGET, FEATURES)


# Error case: a feature is not in the data
def test_validate_train_features_missing_column():
    train_data = make_train_data().drop(columns="school")
    with pytest.raises(ValueError, match="not in the data: school"):
        validate_train_features(train_data, TARGET, FEATURES)


# Error case: a feature with a single value
def test_validate_train_features_constant_feature():
    train_data = make_train_data()
    train_data["school"] = "Gabriel Pereira"
    with pytest.raises(ValueError, match="only one value: school"):
        validate_train_features(train_data, TARGET, FEATURES)


# Error case: a feature that is a copy of the target (a data leak)
def test_validate_train_features_target_leak():
    train_data = make_train_data()
    train_data["leak"] = train_data[TARGET]
    with pytest.raises(ValueError, match="between the target and these features"):
        validate_train_features(train_data, TARGET, [*FEATURES, "leak"])


# Error case: two features that are copies of each other
def test_validate_train_features_copied_feature():
    train_data = make_train_data()
    train_data["mother_edu_copy"] = train_data["mother_edu"] * 2
    with pytest.raises(ValueError, match="between these features"):
        validate_train_features(train_data, TARGET, [*FEATURES, "mother_edu_copy"])
