"""Clean and validate the raw student math data, and split it in train and test.

Reads the raw UCI student performance (mathematics) data, runs the 11 data
validation checks, cleans the data, and writes a cleaned file, a training set
(75%) and a test set (25%). Every failed check stops the script with an error
before any data is written, because a problem in the raw data needs a person
to look at it before we use the data.

Checks 2 to 11 are in src/validate_data.py. They are numbered as in the data
validation checklist:
https://ubc-dsci.github.io/reproducible-and-trustworthy-workflows-for-data-science/lectures/data-validation.html#data-validation-checklist
"""

import os
import sys
from pathlib import Path

import click
import pandas as pd
from sklearn.model_selection import train_test_split

# Allow imports from the repository's src/ directory.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.validate_data import validate_raw_data, validate_train_features

# All 33 columns of student-mat.csv, in order.
# Reference: https://archive.ics.uci.edu/dataset/320/student+performance
RAW_COLUMNS = [
    "school", "sex", "age", "address", "famsize", "Pstatus", "Medu", "Fedu",
    "Mjob", "Fjob", "reason", "guardian", "traveltime", "studytime", "failures",
    "schoolsup", "famsup", "paid", "activities", "nursery", "higher", "internet",
    "romantic", "famrel", "freetime", "goout", "Dalc", "Walc", "health",
    "absences", "G1", "G2", "G3",
]  # fmt: skip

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
        # keep blank lines, so that the empty-row check can find them
        student_math = pd.read_csv(raw_data, sep=";", skip_blank_lines=False)
    except (pd.errors.ParserError, pd.errors.EmptyDataError, UnicodeDecodeError) as e:
        raise click.ClickException(f"{raw_data} is not a readable CSV file: {e}")
    if student_math.shape[1] == 1:
        raise click.ClickException(
            f"{raw_data} has only one column: is it separated by semicolons?"
        )

    # checks 2 to 9 on the raw data
    try:
        validate_raw_data(student_math, RAW_COLUMNS, VALUE_RANGES, CATEGORY_LEVELS)
    except ValueError as e:
        raise click.ClickException(str(e))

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

    # checks 8, 10 and 11 on the training data only,
    # so we don't learn anything from the test data
    try:
        validate_train_features(student_math_train, TARGET, FEATURES)
    except ValueError as e:
        raise click.ClickException(str(e))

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
