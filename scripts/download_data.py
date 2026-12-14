"""Download the UCI student performance mathematics data."""

import os
import sys
from pathlib import Path

import click

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.download_data import download_data


@click.command()
@click.option(
    "--url",
    required=True,
    help="URL of the outer UCI student performance ZIP archive.",
)
@click.option(
    "--output-file",
    type=click.Path(dir_okay=False, path_type=Path),
    required=True,
    help="Path for the extracted student-mat.csv file.",
)
def main(url: str, output_file: Path) -> None:
    """Download the archive and extract its nested mathematics CSV."""
    saved_file = download_data(url, output_file)
    click.echo(f"Saved mathematics data to {saved_file}")


if __name__ == "__main__":
    main()
