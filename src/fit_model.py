"""Select and fit a classification model using training data."""

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier


TARGET_COLUMN = "paid_classes"

CATEGORICAL_COLUMNS = [
    "mother_job",
    "father_job",
    "family_size",
    "parent_status",
    "studytime",
    "family_support",
    "school",
    "address",
]

NUMERIC_COLUMNS = ["mother_edu", "father_edu", "past_failures"]

FEATURE_COLUMNS = CATEGORICAL_COLUMNS + NUMERIC_COLUMNS
CV_FOLDS = 5


def fit_and_select_model(
    train_df: pd.DataFrame,
    seed: int = 522,
) -> tuple[str, Pipeline, pd.DataFrame]:
    """Select a model with cross-validation, then fit it on all training data.

    Args:
        train_df: Training data with the target and all selected predictors.
        seed: Random seed used for cross-validation and model fitting.

    Returns:
        A tuple containing the selected model's name, the fitted preprocessing
        and classification pipeline, and a table of cross-validation results.

    Raises:
        TypeError: If train_df is not a pandas DataFrame.
        ValueError: If required columns are missing, model columns contain
            missing values, target labels are invalid, or either target class
            has fewer than five rows.
    """
    if not isinstance(train_df, pd.DataFrame):
        raise TypeError("train_df must be a pandas DataFrame.")

    required_columns = [TARGET_COLUMN, *FEATURE_COLUMNS]
    missing_columns = sorted(set(required_columns) - set(train_df.columns))
    if missing_columns:
        raise ValueError(
            "Training data is missing required columns: "
            + ", ".join(missing_columns)
        )

    if train_df.empty:
        raise ValueError("Training data must contain rows.")

    model_data = train_df[required_columns]
    if model_data.isna().any().any():
        raise ValueError("Training data has missing values in model columns.")

    for column in NUMERIC_COLUMNS:
        if not pd.api.types.is_numeric_dtype(train_df[column]):
            raise ValueError(f"{column} must be numeric.")

    y_train = train_df[TARGET_COLUMN].astype(str)
    if set(y_train.unique()) != {"yes", "no"}:
        raise ValueError("paid_classes must contain both 'yes' and 'no'.")

    class_counts = y_train.value_counts()
    if class_counts.min() < CV_FOLDS:
        raise ValueError(
            f"Each paid_classes group needs at least {CV_FOLDS} rows "
            "for five-fold cross-validation."
        )

    X_train = train_df[FEATURE_COLUMNS]

    preprocessor = ColumnTransformer(
        transformers=[
            ("numeric", StandardScaler(), NUMERIC_COLUMNS),
            (
                "categorical",
                OneHotEncoder(handle_unknown="ignore"),
                CATEGORICAL_COLUMNS,
            ),
        ]
    )

    model_choices = {
        "Logistic regression": LogisticRegression(
            max_iter=1000,
            random_state=seed,
        ),
        "Decision tree (depth 4)": DecisionTreeClassifier(
            max_depth=4,
            random_state=seed,
        ),
        "Random forest": RandomForestClassifier(
            n_estimators=100,
            max_depth=5,
            random_state=seed,
            n_jobs=-1,
        ),
    }

    cv = StratifiedKFold(
        n_splits=CV_FOLDS,
        shuffle=True,
        random_state=seed,
    )

    pipelines = {}
    cv_rows = []

    for model_name, classifier in model_choices.items():
        pipeline = Pipeline(
            [
                ("preprocess", preprocessor),
                ("classifier", classifier),
            ]
        )

        scores = cross_val_score(
            pipeline,
            X_train,
            y_train,
            cv=cv,
            scoring="accuracy",
            error_score="raise",
        )

        pipelines[model_name] = pipeline
        cv_rows.append(
            {
                "Model": model_name,
                "Mean validation accuracy": scores.mean(),
                "SD across folds": scores.std(),
            }
        )

    cv_results = (
        pd.DataFrame(cv_rows)
        .sort_values("Mean validation accuracy", ascending=False)
        .reset_index(drop=True)
    )

    best_model_name = cv_results.loc[0, "Model"]
    best_model = pipelines[best_model_name]
    best_model.fit(X_train, y_train)

    return best_model_name, best_model, cv_results