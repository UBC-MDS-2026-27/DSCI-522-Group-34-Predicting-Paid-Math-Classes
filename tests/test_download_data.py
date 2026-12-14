"""Tests for the download_data function."""

import pytest

from src.download_data import download_data

URL = "https://archive.ics.uci.edu/static/public/320/student+performance.zip"


# Normal case 1: the CSV file is created
def test_download_data_creates_file(tmp_path):
    output_file = tmp_path / "student-mat.csv"
    download_data(URL, output_file)
    assert output_file.exists()


# Normal case 2: the function returns the path of the saved file
def test_download_data_returns_path(tmp_path):
    output_file = tmp_path / "student-mat.csv"
    assert download_data(URL, output_file) == output_file


# Edge case: the output folder doesn't exist yet
def test_download_data_new_folder(tmp_path):
    output_file = tmp_path / "new_folder" / "student-mat.csv"
    download_data(URL, output_file)
    assert output_file.exists()


# Error case: url is not a string
def test_download_data_url_not_string(tmp_path):
    with pytest.raises(TypeError):
        download_data(123, tmp_path / "student-mat.csv")
