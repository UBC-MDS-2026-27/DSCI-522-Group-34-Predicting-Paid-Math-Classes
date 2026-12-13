"""Compare classifiers and evaluate the selected model on held-out student data."""

import sys
from pathlib import Path

import altair as alt
import click
import joblib
import pandas as pd

# Allow imports from the repository's src/ directory.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.fit_model import fit_and_select_model
from src.evaluate_model import evaluate_model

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
    test_results, confusion = evaluate_model(
        best_model,
        best_model_name,
        train_df,
        test_df,
    )

    test_results.to_csv(
        output_dir / "model_test_results.csv", index=False
    )
    click.echo(test_results.to_string(index=False))

    cm = confusion.to_numpy()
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
