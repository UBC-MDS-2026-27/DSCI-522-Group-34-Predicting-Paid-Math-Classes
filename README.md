# Predicting Extra Paid Mathematics Classes from Student Background

**Authors:** Chengyan Zhao, Vikasini Senthilkumar, Shorya Jain, Arunark Singh

This project was completed for DSCI 522 (Data Science Workflows), a course in the Master of Data Science program at the University of British Columbia.

**Rendered report:** [View the report on GitHub Pages](https://ubc-mds-2026-27.github.io/DSCI-522-Group-34-Predicting-Paid-Math-Classes/)

## Summary

We asked whether students' family backgrounds and study-related characteristics can predict whether they attend extra paid mathematics classes. Using records for 395 students at two Portuguese secondary schools, we compared logistic regression, a shallow decision tree and a random forest with five-fold cross-validation. Logistic regression performed best, with a mean validation accuracy of 64.2%. On the held-out test set it reached 58.6% accuracy, only modestly above the 54.5% achieved by always predicting the most common outcome. This suggests that family background and study habits carry some information about who attends paid classes, but not enough to predict reliably for an individual student. The data cover only two schools, the predictors leave out factors such as family income and a student's reasons for seeking extra help, and the results describe associations rather than causes.

## Data

We use the mathematics file of the *Student Performance* data set (Cortez, 2008), available from the [UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/320/student+performance) under a [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) license. It contains 395 students from two Portuguese secondary schools, collected through school reports and questionnaires, with one row per student. Our response variable is whether a student attended extra paid mathematics classes (yes or no). Our predictors are parents' education and occupations, family size, parents' cohabitation status, weekly study time, past class failures, family educational support, school, and home address type. We exclude the three period grades because they may already reflect tutoring participation.

The `download_data.py` script downloads the data into `data/raw/`. The `clean_split_data.py` script then validates the raw data, cleans it, and writes the cleaned data and the train/test split to `data/processed/`. The `Makefile` runs these scripts for you, as described under Usage.

The original UCI archive also contains `student-por.csv` (Portuguese language course data), `student-merge.R` (a script for merging the two course datasets), and `student.txt` (the dataset codebook). These files were obtained during the initial manual download and are not required to reproduce our analysis. The automated download script extracts only `student-mat.csv`, which is the sole raw data file used in our analysis. Variable definitions and valid values are documented on the [UCI Student Performance dataset page](https://archive.ics.uci.edu/dataset/320/student+performance).

## Usage

We run the analysis in a Docker container so everyone uses the same software and package versions. The image is available on [Docker Hub](https://hub.docker.com/r/arunark3/dsci-522-group-34-repository).

Install and launch [Docker Desktop](https://www.docker.com/get-started/). Clone the repository and move into it.

```bash
git clone https://github.com/UBC-MDS-2026-27/DSCI-522-Group-34-Predicting-Paid-Math-Classes.git
cd DSCI-522-Group-34-Predicting-Paid-Math-Classes
```

Run the following commands from the repository root.

### 1. Create an SSH key

If you do not already have an Ed25519 SSH key at the default location, run the following command and press Enter at each prompt.

```bash
ssh-keygen -t ed25519
```

If the public key is missing when you first run the container, Docker can create a directory named `~/.ssh/id_ed25519.pub`. If that ever happens, remove the directory and run `ssh-keygen` before trying to connect to the container over SSH. 

### 2. Download the Docker image

```bash
docker compose pull
```

### 3. Run the analysis

The `Makefile` runs the whole analysis with one command. It downloads the data, validates, cleans and splits it, explores the training data, fits and evaluates the models, renders the report, and copies the report to `docs/index.html` for GitHub Pages. Make only reruns a step when its input data or script has changed, so running the command a second time does nothing.

```bash
docker compose run --rm analysis-env make all
```

The download step needs an internet connection. The scripts use the random seed 522, so they give the same split and the same results every time they run. When the command finishes, open `analysis/predicting-paid-math-classes.html` in your browser to view the report.

To delete everything the analysis made and start again from scratch, run the command below. It keeps the raw data and `docs/`, because GitHub Pages serves the report from there.

```bash
docker compose run --rm analysis-env make clean
```

To see all the arguments a script takes, run it with `--help`, for example:

```bash
docker compose run --rm analysis-env uv run python scripts/clean_split_data.py --help
```

### 4. Run the tests

The tests for our functions in `src/` are in `tests/`. Run them all with:

```bash
docker compose run --rm analysis-env make test
```

## Contributing

We welcome contributions. Please read [CONTRIBUTING.md](CONTRIBUTING.md) and follow our [Code of Conduct](CODE_OF_CONDUCT.md).

## Dependencies

- R 4.6 with the packages pinned in [`renv.lock`](renv.lock), mainly tidyverse, reticulate, rmarkdown and knitr.
- Python 3.14 with all direct dependencies specified in [`pyproject.toml`](pyproject.toml) and exact resolved package versions recorded in [`uv.lock`](uv.lock).
- [uv](https://docs.astral.sh/uv/), [renv](https://rstudio.github.io/renv/), [Quarto](https://quarto.org/) and [GNU Make](https://www.gnu.org/software/make/).
- The Docker image is built from the [`Dockerfile`](Dockerfile), which installs the software and packages needed to run the analysis.

## Repository structure

```
.
├── README.md
├── CHANGELOG.md                               # fixes made in response to feedback
├── CODE_OF_CONDUCT.md
├── CONTRIBUTING.md
├── LICENSE.md
├── Makefile                                   # runs the whole analysis (make all)
├── Dockerfile                                 # builds the analysis image
├── docker-compose.yml                         # runs the image from Docker Hub
├── .gitattributes                             # keeps LF line endings for the Makefile
├── .gitignore                                 # files Git should not track (e.g. .venv/data/processed/, results/)
├── .github/workflows/publish-dockerhub.yml    # builds and publishes the image
├── pyproject.toml, uv.lock, .python-version   # Python environment (uv)
├── renv.lock, .Rprofile, renv/, DESCRIPTION   # R environment (renv)
├── DSCI-522-Group-34-Predicting-Paid-Math-Classes.Rproj  # RStudio project file
├── scripts/
│   ├── download_data.py                       # step 1: downloads the raw data
│   ├── clean_split_data.py                    # step 2: validates, cleans and splits the data
│   ├── eda.py                                 # step 3: exploratory table and figures
│   └── fit_evaluate.py                        # step 4: fits and evaluates the models
├── src/                                       # functions used by the scripts
│   ├── download_data.py
│   ├── validate_data.py
│   ├── fit_model.py
│   └── evaluate_model.py
├── tests/                                     # tests for the functions in src/
├── data/
│   ├── raw/                                   # data downloaded from UCI (made by make all)
│   └── processed/                             # cleaned data and train/test split (made by make all)
├── results/                                   # figures, tables and the fitted model (made by make all)
├── analysis/
│   ├── predicting-paid-math-classes.qmd       # report source (make all renders it to .html)
│   └── references.bib                         # references cited in the report
└── docs/
    ├── index.html                             # copy of the report, published on GitHub Pages
    └── .nojekyll
```

## Licenses

- The code in this project is licensed under the **MIT License**.
- The report is licensed under the **Creative Commons Attribution-NonCommercial-NoDerivatives 4.0 International License (CC BY-NC-ND 4.0)**.

See [LICENSE.md](LICENSE.md) for the full text of both licenses. The data set is licensed separately by its author under CC BY 4.0.

## AI use statement

We used generative AI in parts of this project. Claude (Anthropic) was used to help draft the README, CODE_OF_CONDUCT, CONTRIBUTING and LICENSE files, to troubleshoot the renv and uv environment setup, and to help write the data validation functions and their tests, the Makefile, and the exploratory figures of parents' education and occupation.

The research question, data set choice and report were developed by the team, and every AI-assisted change was reviewed, tested and merged by team members through pull requests. No AI instruction files (such as a `CLAUDE.md`) were used. Issues, pull requests and reviews in this repository were created by team members, not by AI tools.

Example prompts:

- "Update our README for the UCI Student Performance data set, and our repository link."
- "How do I add reticulate to our renv lockfile?"
- "Write a Makefile that runs our analysis scripts, renders the report and publishes it to docs/."

## References

Cortez, P. (2008). *Student Performance* [Data set]. UCI Machine Learning Repository. <https://doi.org/10.24432/C5TG7T>

Cortez, P., & Silva, A. M. G. (2008). Using data mining to predict secondary school student performance. In *Proceedings of the 5th Annual Future Business Technology Conference* (pp. 5–12). EUROSIS.