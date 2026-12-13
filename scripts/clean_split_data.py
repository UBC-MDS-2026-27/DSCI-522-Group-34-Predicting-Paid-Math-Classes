"""Clean and validate the raw student math data, and split it in train and test.

Reads the raw UCI student performance (mathematics) data, runs the 11 data
validation checks, cleans the data, and writes a cleaned file, a training set
(75%) and a test set (25%). Every failed check stops the script with an error
before any data is written, because a problem in the raw data needs a person
to look at it before we use the data.

The checks are numbered as in the data validation checklist:
https://ubc-dsci.github.io/reproducible-and-trustworthy-workflows-for-data-science/lectures/data-validation.html#data-validation-checklist
"""

import os

import click
import pandas as pd
import pandera.pandas as pa
from sklearn.model_selection import train_test_split

# All 33 columns of student-mat.csv, in order.
# Reference: https://archive.ics.uci.edu/dataset/320/student+performance

RAW_COLUMNS = [
    "school", "sex", "age", "address", "famsize", "Pstatus", "Medu", "Fedu",
    "Mjob", "Fjob", "reason", "guardian", "traveltime", "studytime", "failures",
    "schoolsup", "famsup", "paid", "activities", "nursery", "higher", "internet",
    "romantic", "famrel", "freetime", "goout", "Dalc", "Walc", "health",
    "absences", "G1", "G2", "G3",
]  # fmt: skip

# The response and the 11 predictors we use, with their new names
COLUMN_NAMES = {
    "paid": "paid_classes",
    "Medu": "mother_edu",
    "Fedu": "father_edu",
    "Mjob": "mother_job",
    "Fjob": "father_job",
    "famsize": "family_size",
    "Pstatus": "parent_status",
    "studytime": "studytime",
    "failures": "past_failures",
    "famsup": "family_support",
    "school": "school",
    "address": "address",
}
TARGET = "paid_classes"
FEATURES = [name for name in COLUMN_NAMES.values() if name != TARGET]

# The documented range of each numeric column (UCI dataset documentation).
VALUE_RANGES = {
    "Medu": (0, 4),
    "Fedu": (0, 4),
    "studytime": (1, 4),
    "failures": (0, 4),
}

# The documented levels of each categorical column (UCI dataset documentation).
JOBS = ["teacher", "health", "services", "at_home", "other"]
CATEGORY_LEVELS = {
    "paid": ["yes", "no"],
    "Mjob": JOBS,
    "Fjob": JOBS,
    "famsize": ["LE3", "GT3"],
    "Pstatus": ["T", "A"],
    "famsup": ["yes", "no"],
    "school": ["GP", "MS"],
    "address": ["U", "R"],
}

# our models can't use missing values, and the data set is documented to have none
MAX_MISSING = 0
# each class should make up at least this share of the rows
MIN_CLASS_SHARE = 0.2
# a feature that almost gives away the response suggests a data leak
MAX_TARGET_CORRELATION = 0.9
# a pair of features this similar suggests a copied column
MAX_FEATURE_CORRELATION = 0.9


@click.command()
@click.option(
    "--raw-data",
    type=click.Path(exists=True, dir_okay=False),
    required=True,
    help="Path to the raw data file (student-mat.csv).",
)
@click.option(
    "--data-to",
    type=click.Path(file_okay=False),
    required=True,
    help="Folder to save the cleaned, training and test data in "
    "(created if it doesn't exist).",
)
@click.option(
    "--seed",
    type=int,
    default=522,
    show_default=True,
    help="Random seed for the train/test split.",
)
def main(raw_data, data_to, seed):
    """Validate and clean the raw data, and split it into training and test sets."""
    # check 1: correct file format (a semicolon-separated .csv file with a header)
    if not raw_data.endswith(".csv"):
        raise click.ClickException(f"Expected a .csv file, but got {raw_data}.")
    try:
        # keep blank lines, so that check 3 can find them
        student_math = pd.read_csv(raw_data, sep=";", skip_blank_lines=False)
    except (pd.errors.ParserError, pd.errors.EmptyDataError, UnicodeDecodeError) as e:
        raise click.ClickException(f"{raw_data} is not a readable CSV file: {e}")
    if student_math.shape[1] == 1:
        raise click.ClickException(
            f"{raw_data} has only one column: is it separated by semicolons?"
        )

    # check 2: correct column names (none missing, extra or in the wrong order)
    if list(student_math.columns) != RAW_COLUMNS:
        missing = [c for c in RAW_COLUMNS if c not in student_math.columns]
        extra = [c for c in student_math.columns if c not in RAW_COLUMNS]
        raise click.ClickException(
            "The columns are not the expected ones.\n"
            f"Missing: {missing}\nUnexpected: {extra}"
        )

    # check 3: no empty observations
    # We stop here, because an empty row would also fail most checks below.
    empty = student_math.index[student_math.isna().all(axis="columns")]
    if not empty.empty:
        raise click.ClickException(
            "Empty rows found on these lines of the file: "
            + ", ".join(str(i + 2) for i in empty)
        )

    # check 6: no duplicate observations (the same student in twice)
    # We compare all 33 columns, because different students can share the
    # values of the 12 columns we use.
    duplicated = student_math.index[student_math.duplicated()]
    if not duplicated.empty:
        raise click.ClickException(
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
                for column, (low, high) in VALUE_RANGES.items()
            },
            # check 8: correct category levels
            **{
                column: pa.Column(
                    str, [missing_check, pa.Check.isin(levels)], nullable=True
                )
                for column, levels in CATEGORY_LEVELS.items()
            },
        },
    )

    # Run all the checks and report every failure, not only the first
    try:
        schema.validate(student_math, lazy=True)
    except pa.errors.SchemaErrors as e:
        failures = e.failure_cases[["column", "check", "failure_case", "index"]]
        raise click.ClickException(
            f"The raw data failed validation:\n{failures.to_string(index=False)}"
        )

    # check 9: target follows the expected distribution
    # (reindex, so a class with no rows at all has a share of 0)
    class_shares = (
        student_math["paid"]
        .value_counts(normalize=True)
        .reindex(["yes", "no"], fill_value=0)
    )
    if class_shares.min() < MIN_CLASS_SHARE:
        raise click.ClickException(
            f"A class has less than {MIN_CLASS_SHARE:.0%} of the rows:\n"
            f"{class_shares.to_string()}"
        )

    # clean the data: keep the response and the 11 predictors, give them
    # clearer names, and replace short codes with readable labels
    student_math_clean = student_math[list(COLUMN_NAMES)].rename(columns=COLUMN_NAMES)
    student_math_clean["address"] = student_math_clean["address"].map(
        {"U": "urban", "R": "rural"}
    )
    student_math_clean["parent_status"] = student_math_clean["parent_status"].map(
        {"T": "together", "A": "apart"}
    )
    student_math_clean["family_size"] = student_math_clean["family_size"].map(
        {"LE3": "3 or fewer", "GT3": "greater than 3"}
    )
    student_math_clean["school"] = student_math_clean["school"].map(
        {"GP": "Gabriel Pereira", "MS": "Mousinho da Silveira"}
    )
    student_math_clean["studytime"] = student_math_clean["studytime"].map(
        {1: "<2 hours", 2: "2-5 hours", 3: "5-10 hours", 4: ">10 hours"}
    )

    # split the data into training (75%) and test (25%) sets
    student_math_train, student_math_test = train_test_split(
        student_math_clean,
        test_size=0.25,
        stratify=student_math_clean[TARGET],
        random_state=seed,
    )

    # The correlation checks use the training data only,
    # so we don't learn anything from the test data.
    # check 8: no single values (a feature with one value can't help to
    # predict the response, and checks 10 and 11 can't check it)
    constant = [c for c in FEATURES if student_math_train[c].nunique() == 1]
    if constant:
        raise click.ClickException(
            f"These features have only one value: {', '.join(constant)}"
        )

    # .corr() needs numbers, so we one-hot encode the categorical features
    # (dropping one level of each) and turn the response into 0 and 1
    encoded = pd.get_dummies(student_math_train[FEATURES], drop_first=False, dtype=int)
    is_paid = (student_math_train[TARGET] == "yes").astype(int)

    # check 10: no anomalous correlations between target and features
    target_correlations = encoded.corrwith(is_paid).abs()
    anomalous = target_correlations[target_correlations > MAX_TARGET_CORRELATION]
    if not anomalous.empty:
        raise click.ClickException(
            "Anomalous correlations between the target and these features:\n"
            f"{anomalous.to_string()}"
        )

    # check 11: no anomalous correlations between features
    # Levels of the same feature are skipped: a student has only one of them,
    # so they are correlated by construction.
    feature_of = {
        column: next(f for f in FEATURES if column == f or column.startswith(f + "_"))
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
        raise click.ClickException(
            "Anomalous correlations between these features:\n" + "\n".join(anomalous)
        )

    os.makedirs(data_to, exist_ok=True)
    student_math_clean.to_csv(
        os.path.join(data_to, "student_math_clean.csv"), index=False
    )
    student_math_train.to_csv(
        os.path.join(data_to, "student_math_train.csv"), index=False
    )
    student_math_test.to_csv(
        os.path.join(data_to, "student_math_test.csv"), index=False
    )


if __name__ == "__main__":
    main()
