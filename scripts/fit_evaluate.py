"""Compare classifiers and evaluate the selected model on held-out student data."""

import sys
from pathlib import Path

import altair as alt
import click
import joblib
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)

# Allow imports from the repository's src/ directory.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.fit_model import FEATURE_COLUMNS, fit_and_select_model


@click.command()
@click.option(
    "--train-data",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    required=True,
    help="Path to the training CSV file.",
)
@click.option(
    "--test-data",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    required=True,
    help="Path to the test CSV file.",
)
@click.option(
    "--output-dir",
    type=click.Path(file_okay=False, path_type=Path),
    required=True,
    help="Directory for the fitted model, figures, and tables.",
)
@click.option(
    "--seed",
    type=int,
    default=522,
    show_default=True,
    help="Random seed for cross-validation and model fitting.",
)
def main(train_data, test_data, output_dir, seed):
    """Fit and evaluate classifiers that predict paid mathematics tutoring."""
    train_df = pd.read_csv(train_data)
    test_df = pd.read_csv(test_data)
    output_dir.mkdir(parents=True, exist_ok=True)
    click.echo(f"Loaded {len(train_df)} training rows and {len(test_df)} test rows.")

    y_train = train_df["paid_classes"].astype(str)
    y_test = test_df["paid_classes"].astype(str)

    # Select and fit a model using training data only.
    best_model_name, best_model, cv_results = fit_and_select_model(
        train_df,
        seed=seed,
    )

    cv_results.to_csv(output_dir / "model_cv_results.csv", index=False)
    click.echo(cv_results.to_string(index=False))

    cv_chart = (
        alt.Chart(cv_results)
        .mark_bar()
        .encode(
            x=alt.X("Model:N", sort="-y", title="Model"),
            y=alt.Y(
                "Mean validation accuracy:Q",
                scale=alt.Scale(domain=[0, 1]),
                title="Mean validation accuracy",
            ),
        )
        .properties(
            width=450,
            height=280,
            title="Model accuracy across five validation folds",
        )
    )
    cv_chart.save(output_dir / "model_cv_accuracy.png")

    model_path = output_dir / "best_model.joblib"
    joblib.dump(best_model, model_path)
    click.echo(f"Saved {best_model_name} to {model_path}")

    # Evaluate the fitted model on held-out test data.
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
    test_results.to_csv(output_dir / "model_test_results.csv", index=False)
    click.echo(test_results.to_string(index=False))

    cm = confusion_matrix(y_test, test_predictions, labels=["no", "yes"])
    confusion = pd.DataFrame(
        cm,
        index=pd.Index(["no", "yes"], name="Actual"),
        columns=pd.Index(["no", "yes"], name="Predicted"),
    )
    confusion.to_csv(output_dir / "confusion_matrix.csv")
    click.echo(confusion.to_string())

    cm_long = confusion.reset_index().melt(
        id_vars="Actual",
        var_name="Predicted",
        value_name="Count",
    )

    base = alt.Chart(cm_long).encode(
        x=alt.X("Predicted:N", sort=["no", "yes"], title="Predicted outcome"),
        y=alt.Y("Actual:N", sort=["no", "yes"], title="Actual outcome"),
    )
    cells = base.mark_rect().encode(
        color=alt.Color(
            "Count:Q",
            scale=alt.Scale(scheme="blues", domain=[0, int(cm.max())]),
            title="Students",
        )
    )
    labels = base.mark_text(fontSize=18).encode(
        text="Count:Q",
        color=alt.condition(
            alt.datum.Count > cm.max() / 2,
            alt.value("white"),
            alt.value("black"),
        ),
    )
    chart = (cells + labels).properties(
        width=300,
        height=260,
        title="Held-out test confusion matrix",
    )
    chart.save(output_dir / "confusion_matrix.png")


if __name__ == "__main__":
    main()