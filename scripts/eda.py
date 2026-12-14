"""Summarize and plot paid math class participation in the training data."""

from pathlib import Path

import altair as alt
import click
import pandas as pd

STUDYTIME_ORDER = ["<2 hours", "2-5 hours", "5-10 hours", ">10 hours"]


@click.command()
@click.option(
    "--input-data",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    required=True,
    help="Path to the processed training CSV file.",
)
@click.option(
    "--results-dir",
    type=click.Path(file_okay=False, path_type=Path),
    required=True,
    help="Folder for the EDA table and figure; created if it does not exist.",
)
def main(input_data: Path, results_dir: Path) -> None:
    """Save the paid-class summary table and study-time participation chart."""
    try:
        train_df = pd.read_csv(input_data)
    except (
        pd.errors.ParserError,
        pd.errors.EmptyDataError,
        UnicodeDecodeError,
    ) as error:
        raise click.ClickException(f"Could not read the input CSV: {error}") from error

    required_columns = {"paid_classes", "studytime"}
    missing_columns = required_columns - set(train_df.columns)
    if missing_columns:
        raise click.ClickException(
            "Input data is missing required columns: "
            + ", ".join(sorted(missing_columns))
        )
    if train_df.empty:
        raise click.ClickException("The training data file has no rows.")

    results_dir.mkdir(parents=True, exist_ok=True)

    # Table 1: number and percentage of students in each response group.
    paid_summary = (
        train_df["paid_classes"]
        .value_counts(dropna=False)
        .rename_axis("Attended paid classes")
        .reset_index(name="Students")
    )
    paid_summary["Percent"] = (100 * paid_summary["Students"] / len(train_df)).round(1)
    paid_summary.to_csv(results_dir / "paid_classes_summary.csv", index=False)

    # Figure 1: participation rate within each weekly study-time group.
    study_summary = (
        train_df.dropna(subset=["studytime", "paid_classes"])
        .assign(attend=lambda frame: frame["paid_classes"].eq("yes"))
        .groupby("studytime", as_index=False)
        .agg(
            participation_rate=("attend", "mean"),
            n_students=("attend", "size"),
        )
    )

    study_summary["label"] = (
        (study_summary["participation_rate"] * 100).round().astype(int).astype(str)
        + "% (n="
        + study_summary["n_students"].astype(str)
        + ")"
    )

    study_summary["studytime"] = pd.Categorical(
        study_summary["studytime"],
        categories=STUDYTIME_ORDER,
        ordered=True,
    )
    study_summary = study_summary.sort_values("studytime")

    chart = (
        alt.Chart(study_summary)
        .mark_bar()
        .encode(
            y=alt.Y(
                "studytime:N",
                title="Weekly study time",
                sort=STUDYTIME_ORDER,
            ),
            x=alt.X(
                "participation_rate:Q",
                title="Percentage attending paid mathematics classes",
                axis=alt.Axis(format=".0%"),
                scale=alt.Scale(domain=[0, 1]),
            ),
        )
        + alt.Chart(study_summary)
        .mark_text(
            align="right",
            dx=-5,
            color="white",
        )
        .encode(
            y=alt.Y("studytime:N", sort=STUDYTIME_ORDER),
            x="participation_rate:Q",
            text="label:N",
        )
    ).properties(width=500, height=180)

    chart_path = results_dir / "studytime_paid_participation.png"
    try:
        chart.save(str(chart_path))
    except ImportError as error:
        raise click.ClickException(
            "Saving the Altair chart as PNG requires vl-convert-python. "
            "Add it to the project environment, update the lock file, "
            "and rebuild the Docker image."
        ) from error

    click.echo(f"Saved table to {results_dir / 'paid_classes_summary.csv'}")
    click.echo(f"Saved chart to {chart_path}")


if __name__ == "__main__":
    main()
