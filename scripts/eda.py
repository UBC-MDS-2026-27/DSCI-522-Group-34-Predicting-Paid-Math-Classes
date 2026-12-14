"""Summarize and plot paid math class participation in the training data."""

from pathlib import Path

import altair as alt
import click
import pandas as pd

STUDYTIME_ORDER = ["<2 hours", "2-5 hours", "5-10 hours", ">10 hours"]

# Parents' education levels, as documented by UCI
EDUCATION_LABELS = {
    0: "None",
    1: "Primary (to 4th grade)",
    2: "5th to 9th grade",
    3: "Secondary",
    4: "Higher",
}
EDUCATION_ORDER = list(EDUCATION_LABELS.values())

# Parents' occupations, with readable labels
JOB_LABELS = {
    "teacher": "Teacher",
    "health": "Health care",
    "services": "Civil services",
    "at_home": "At home",
    "other": "Other",
}
JOB_ORDER = list(JOB_LABELS.values())


def parent_participation(train_df, mother_column, father_column, labels):
    """Summarize paid-class participation by a mother and a father variable.

    Returns one row per parent and level, with the participation rate,
    the number of students, and a text label such as "45% (n=78)".
    """
    rows = []
    for parent, column in [("Mother", mother_column), ("Father", father_column)]:
        summary = (
            train_df.assign(attend=train_df["paid_classes"].eq("yes"))
            .groupby(column, as_index=False)
            .agg(
                participation_rate=("attend", "mean"),
                n_students=("attend", "size"),
            )
            .rename(columns={column: "level"})
        )
        summary["level"] = summary["level"].map(labels)
        summary["parent"] = parent
        rows.append(summary)
    summary = pd.concat(rows, ignore_index=True)
    summary["label"] = (
        (summary["participation_rate"] * 100).round().astype(int).astype(str)
        + "% (n="
        + summary["n_students"].astype(str)
        + ")"
    )
    return summary


def parent_participation_chart(summary, level_title, level_order):
    """Plot participation by level, with one panel for each parent."""
    bars = (
        alt.Chart()
        .mark_bar()
        .encode(
            y=alt.Y("level:N", title=level_title, sort=level_order),
            x=alt.X(
                "participation_rate:Q",
                title="Percentage attending paid mathematics classes",
                axis=alt.Axis(format=".0%"),
                scale=alt.Scale(domain=[0, 1]),
            ),
        )
    )
    labels = (
        alt.Chart()
        .mark_text(align="left", dx=4)
        .encode(
            y=alt.Y("level:N", sort=level_order),
            x="participation_rate:Q",
            text="label:N",
        )
    )
    return (
        alt.layer(bars, labels, data=summary)
        .properties(width=300, height=160)
        .facet(column=alt.Column("parent:N", title=None, sort=["Mother", "Father"]))
    )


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
    help="Folder for the EDA table and figures; created if it does not exist.",
)
def main(input_data: Path, results_dir: Path) -> None:
    """Save the paid-class summary table and the participation charts."""
    try:
        train_df = pd.read_csv(input_data)
    except (
        pd.errors.ParserError,
        pd.errors.EmptyDataError,
        UnicodeDecodeError,
    ) as error:
        raise click.ClickException(f"Could not read the input CSV: {error}") from error

    required_columns = {
        "paid_classes",
        "studytime",
        "mother_edu",
        "father_edu",
        "mother_job",
        "father_job",
    }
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
    study_summary.to_csv(results_dir / "studytime_paid_participation.csv", index=False)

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

    # Figures 2 and 3: participation by parents' education and occupation.
    education_chart = parent_participation_chart(
        parent_participation(train_df, "mother_edu", "father_edu", EDUCATION_LABELS),
        level_title="Education",
        level_order=EDUCATION_ORDER,
    )
    job_chart = parent_participation_chart(
        parent_participation(train_df, "mother_job", "father_job", JOB_LABELS),
        level_title="Occupation",
        level_order=JOB_ORDER,
    )

    chart_paths = {
        "studytime_paid_participation.png": chart,
        "parent_education_paid_participation.png": education_chart,
        "parent_job_paid_participation.png": job_chart,
    }
    for file_name, figure in chart_paths.items():
        try:
            figure.save(str(results_dir / file_name))
        except ImportError as error:
            raise click.ClickException(
                "Saving the Altair chart as PNG requires vl-convert-python. "
                "Add it to the project environment, update the lock file, "
                "and rebuild the Docker image."
            ) from error

    click.echo(f"Saved table to {results_dir / 'paid_classes_summary.csv'}")
    for file_name in chart_paths:
        click.echo(f"Saved chart to {results_dir / file_name}")


if __name__ == "__main__":
    main()
