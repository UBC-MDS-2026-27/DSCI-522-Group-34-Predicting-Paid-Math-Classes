"""Functions to validate the student math data before and after the split.

The checks are numbered as in the data validation checklist:
https://ubc-dsci.github.io/reproducible-and-trustworthy-workflows-for-data-science/lectures/data-validation.html#data-validation-checklist
"""

import pandas as pd
import pandera.pandas as pa

# our models can't use missing values, and the data set is documented to have none
MAX_MISSING = 0
# each class should make up at least this share of the rows
MIN_CLASS_SHARE = 0.2
# a feature that almost gives away the response suggests a data leak
MAX_TARGET_CORRELATION = 0.9
# a pair of features this similar suggests a copied column
MAX_FEATURE_CORRELATION = 0.9


def validate_raw_data(raw_data, columns, value_ranges, category_levels):
    """Check that the raw student math data is fit to use.

    Runs checks 2 to 9 of the data validation checklist on the raw data:
    column names, empty rows, duplicate rows, missing values, data types,
    value ranges, category levels and the class balance of ``paid``.

    Parameters
    ----------
    raw_data : pandas.DataFrame
        The raw data as read from student-mat.csv, with all 33 columns.
    columns : list of str
        The expected column names, in order.
    value_ranges : dict
        Maps each numeric column to its (lowest, highest) allowed value.
    category_levels : dict
        Maps each categorical column to its list of allowed levels.

    Returns
    -------
    pandas.DataFrame
        The same data, unchanged, if it passes every check.

    Raises
    ------
    TypeError
        If raw_data is not a pandas DataFrame.
    ValueError
        If a check fails. The message names the check and the rows or
        columns that failed it.

    Examples
    --------
    >>> student_math = pd.read_csv("data/raw/student-mat.csv", sep=";")
    >>> validate_raw_data(
    ...     student_math, RAW_COLUMNS, VALUE_RANGES, CATEGORY_LEVELS
    ... )
    """
    if not isinstance(raw_data, pd.DataFrame):
        raise TypeError("raw_data must be a pandas DataFrame.")

    # check 2: correct column names (none missing, extra or in the wrong order)
    if list(raw_data.columns) != list(columns):
        missing = [c for c in columns if c not in raw_data.columns]
        extra = [c for c in raw_data.columns if c not in columns]
        raise ValueError(
            "The columns are not the expected ones.\n"
            f"Missing: {missing}\nUnexpected: {extra}"
        )

    # check 3: no empty observations
    # We stop here, because an empty row would also fail most checks below.
    empty = raw_data.index[raw_data.isna().all(axis="columns")]
    if not empty.empty:
        raise ValueError(
            "Empty rows found on these lines of the file: "
            + ", ".join(str(i + 2) for i in empty)
        )

    # check 6: no duplicate observations (the same student in twice)
    # We compare all 33 columns, because different students can share the
    # values of the 12 columns we use.
    duplicated = raw_data.index[raw_data.duplicated()]
    if not duplicated.empty:
        raise ValueError(
            "Duplicate rows found on these lines of the file: "
            + ", ".join(str(i + 2) for i in duplicated)
        )

    # check 4: missing values not beyond the threshold
    missing_check = pa.Check(
        lambda column: column.isna().mean() <= MAX_MISSING,
        # otherwise pandera drops the missing values before it counts them
        ignore_na=False,
        error=f"More than {MAX_MISSING:.0%} missing values found.",
    )

    schema = pa.DataFrameSchema(
        {
            # check 5: correct data types (int for numbers, str for categories)
            # check 7: no outlier or anomalous values
            **{
                column: pa.Column(
                    int, [missing_check, pa.Check.between(low, high)], nullable=True
                )
                for column, (low, high) in value_ranges.items()
            },
            # check 8: correct category levels
            **{
                column: pa.Column(
                    str, [missing_check, pa.Check.isin(levels)], nullable=True
                )
                for column, levels in category_levels.items()
            },
        },
    )

    # Run all the checks and report every failure, not only the first
    try:
        schema.validate(raw_data, lazy=True)
    except pa.errors.SchemaErrors as e:
        failures = e.failure_cases[["column", "check", "failure_case", "index"]]
        raise ValueError(
            f"The raw data failed validation:\n{failures.to_string(index=False)}"
        )

    # check 9: target follows the expected distribution
    # (reindex, so a class with no rows at all has a share of 0)
    class_shares = (
        raw_data["paid"]
        .value_counts(normalize=True)
        .reindex(["yes", "no"], fill_value=0)
    )
    if class_shares.min() < MIN_CLASS_SHARE:
        raise ValueError(
            f"A class has less than {MIN_CLASS_SHARE:.0%} of the rows:\n"
            f"{class_shares.to_string()}"
        )

    return raw_data


def validate_train_features(train_data, target, features, positive_class="yes"):
    """Check the features of the training data for single values and leaks.

    Runs the checks that use the training data only, so that nothing is
    learned from the test data: no feature with a single value (check 8),
    no feature that almost gives away the target (check 10), and no pair
    of features that are near copies of each other (check 11).

    Parameters
    ----------
    train_data : pandas.DataFrame
        The training data, with the target and every feature in it.
    target : str
        Name of the target column.
    features : list of str
        Names of the feature columns. Categorical features are one-hot
        encoded before the correlations are computed.
    positive_class : str, default "yes"
        The target value that is coded as 1 for the correlations.

    Returns
    -------
    pandas.DataFrame
        The same data, unchanged, if it passes every check.

    Raises
    ------
    TypeError
        If train_data is not a pandas DataFrame.
    ValueError
        If a column is missing or a check fails. The message names the
        features that failed.

    Examples
    --------
    >>> validate_train_features(train, "paid_classes", ["school", "address"])
    """
    if not isinstance(train_data, pd.DataFrame):
        raise TypeError("train_data must be a pandas DataFrame.")

    missing = [c for c in [target, *features] if c not in train_data.columns]
    if missing:
        raise ValueError(f"These columns are not in the data: {', '.join(missing)}")

    # check 8: no single values (a feature with one value can't help to
    # predict the target, and checks 10 and 11 can't check it)
    constant = [c for c in features if train_data[c].nunique() == 1]
    if constant:
        raise ValueError(f"These features have only one value: {', '.join(constant)}")

    # .corr() needs numbers, so we one-hot encode the categorical features
    # (keeping every level) and turn the target into 0 and 1
    encoded = pd.get_dummies(train_data[features], dtype=int)
    is_positive = (train_data[target] == positive_class).astype(int)

    # check 10: no anomalous correlations between target and features
    target_correlations = encoded.corrwith(is_positive).abs()
    anomalous = target_correlations[target_correlations > MAX_TARGET_CORRELATION]
    if not anomalous.empty:
        raise ValueError(
            "Anomalous correlations between the target and these features:\n"
            f"{anomalous.to_string()}"
        )

    # check 11: no anomalous correlations between features
    # Levels of the same feature are skipped: a row has only one of them,
    # so they are correlated by construction. Longer names are matched first,
    # so that a feature called "a_b" is not taken for a level of feature "a".
    by_length = sorted(features, key=len, reverse=True)
    feature_of = {
        column: next(f for f in by_length if column == f or column.startswith(f + "_"))
        for column in encoded.columns
    }
    correlations = encoded.corr().abs()
    anomalous = []
    for i, first in enumerate(encoded.columns):
        for second in encoded.columns[i + 1 :]:
            if feature_of[first] == feature_of[second]:
                continue
            if correlations.loc[first, second] > MAX_FEATURE_CORRELATION:
                anomalous.append(
                    f"{first} and {second}: {correlations.loc[first, second]:.4f}"
                )
    if anomalous:
        raise ValueError(
            "Anomalous correlations between these features:\n" + "\n".join(anomalous)
        )

    return train_data
