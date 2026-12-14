"""Function to download the UCI student performance mathematics data."""

from io import BytesIO
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile


def download_data(url, output_file):
    """
    Download the UCI student performance ZIP, extract student-mat.csv from the nested student.zip, and save it to output_file.

    Parameters
    ----------
    url : str
        URL of the UCI student performance ZIP file.
    output_file : str or Path
        Where to save student-mat.csv.

    Returns
    -------
    Path
        The path of the saved CSV file.
    """
    if not isinstance(url, str):
        raise TypeError("url must be a string.")

    with urlopen(url, timeout=60) as response:
        archive_bytes = response.read()

    with ZipFile(BytesIO(archive_bytes)) as outer_archive:
        nested_zip_bytes = outer_archive.read("student.zip")

    with ZipFile(BytesIO(nested_zip_bytes)) as student_archive:
        csv_file = student_archive.read("student-mat.csv")

    output_file = Path(output_file)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    output_file.write_bytes(csv_file)

    return output_file
