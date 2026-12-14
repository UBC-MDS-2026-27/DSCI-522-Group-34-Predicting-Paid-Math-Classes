# Predicting Extra Paid Mathematics Classes from Student Background

**Authors:** Chengyan Zhao, Vikasini Senthilkumar, Shorya Jain, Arunark Singh

This project was completed for DSCI 522 (Data Science Workflows), a course in the Master of Data Science program at the University of British Columbia.

**Rendered report:** [View the report on GitHub Pages](https://ubc-mds-2026-27.github.io/DSCI-522-Group-34-Predicting-Paid-Math-Classes/)

## Summary

We asked whether students' family backgrounds and study-related characteristics can predict whether they attend extra paid mathematics classes. Using records for 395 students at two Portuguese secondary schools, we compared logistic regression, a shallow decision tree and a random forest with five-fold cross-validation. Logistic regression performed best, with a mean validation accuracy of 64.2%. On the held-out test set it reached 58.6% accuracy, only modestly above the 54.5% achieved by always predicting the most common outcome. This suggests that family background and study habits carry some information about who attends paid classes, but not enough to predict reliably for an individual student. The data cover only two schools, the predictors leave out factors such as family income and a student's reasons for seeking extra help, and the results describe associations rather than causes.

## Data

We use the mathematics file of the *Student Performance* data set (Cortez, 2008), available from the [UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/320/student+performance) under a [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) license. It contains 395 students from two Portuguese secondary schools, collected through school reports and questionnaires, with one row per student. Our response variable is whether a student attended extra paid mathematics classes (yes or no). Our predictors are parents' education and occupations, family size, parents' cohabitation status, weekly study time, past class failures, family educational support, school, and home address type. We exclude the three period grades because they may already reflect tutoring participation.

The `download_data.py` script downloads the data into `data/raw/`. The `clean_split_data.py` script then validates the raw data, cleans it, and writes the cleaned data and the train/test split to `data/processed/`.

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

### 3. Run the analysis scripts

The analysis is split into four scripts in the `scripts/` folder. Run them in the order below, because each script reads the files that the one before it wrote. Every command starts a fresh container with `docker compose run`, and the `--rm` option removes that container automatically when the script finishes.

**Step 1: download the data.** This script downloads the UCI archive, extracts the mathematics file from it, and saves it as `data/raw/student-mat.csv`. It needs an internet connection.

```bash
docker compose run --rm analysis-env uv run python scripts/download_data.py --url https://archive.ics.uci.edu/static/public/320/student+performance.zip --output-file data/raw/student-mat.csv
```

**Step 2: validate, clean and split the data.** This script runs our data validation checks on the raw data, keeps the response and the 11 predictors, and gives them readable names and labels. It then splits the data into a training set (75%) and a test set (25%), and saves `student_math_clean.csv`, `student_math_train.csv` and `student_math_test.csv` in `data/processed/`. If any validation check fails, the script stops with an error that describes the problem and does not write any data.

```bash
docker compose run --rm analysis-env uv run python scripts/clean_split_data.py --raw-data data/raw/student-mat.csv --data-to data/processed --seed 522
```

**Step 3: explore the training data.** This script saves a summary table of paid class participation (`paid_classes_summary.csv`) and a figure of participation by weekly study time (`studytime_paid_participation.png`) in `results/`.

```bash
docker compose run --rm analysis-env uv run python scripts/eda.py --input-data data/processed/student_math_train.csv --results-dir results
```

**Step 4: fit and evaluate the models.** This script compares the three classifiers with five-fold cross-validation, fits the best one on the training set and evaluates it on the test set. It saves the fitted model (`best_model.joblib`), the cross-validation and test results tables, a figure of the cross-validation accuracy, and the confusion matrix as a table and a figure, all in `results/`.

```bash
docker compose run --rm analysis-env uv run python scripts/fit_evaluate.py --train-data data/processed/student_math_train.csv --test-data data/processed/student_math_test.csv --output-dir results --seed 522
```

Steps 2 and 4 use the random seed 522, so they give the same split and the same results every time they run. To see all the arguments a script takes, run it with `--help`, for example:

```bash
docker compose run --rm analysis-env uv run python scripts/clean_split_data.py --help
```

### 4. Render the report

```bash
docker compose run --rm analysis-env uv run quarto render analysis/predicting-paid-math-classes.qmd
```

The report does not compute anything itself: it reads the tables and figures that the scripts saved in `results/`, so run the four scripts first. Open `analysis/predicting-paid-math-classes.html` in your browser to view the report. 

## Contributing

We welcome contributions. Please read [CONTRIBUTING.md](CONTRIBUTING.md) and follow our [Code of Conduct](CODE_OF_CONDUCT.md).

## Dependencies

- R 4.6 with the packages pinned in [`renv.lock`](renv.lock), mainly tidyverse, reticulate, rmarkdown and knitr.
- Python 3.14 with all direct dependencies specified in [`pyproject.toml`](pyproject.toml) and exact resolved package versions recorded in [`uv.lock`](uv.lock).
- [uv](https://docs.astral.sh/uv/), [renv](https://rstudio.github.io/renv/) and [Quarto](https://quarto.org/).
- The Docker image is built from the [`Dockerfile`](Dockerfile), which installs the software and packages needed to run the analysis.

## Repository structure

```
.
├── README.md
├── CODE_OF_CONDUCT.md
├── CONTRIBUTING.md
├── LICENSE.md
├── Dockerfile                                 # builds the analysis image
├── docker-compose.yml                         # runs the image from Docker Hub
├── .github/workflows/publish-dockerhub.yml    # builds and publishes the image
├── pyproject.toml, uv.lock, .python-version   # Python environment (uv)
├── renv.lock, .Rprofile, renv/, DESCRIPTION   # R environment (renv)
├── DSCI-522-Group-34-Repository.Rproj         # RStudio project file
├── scripts/
│   ├── download_data.py                       # step 1: downloads the raw data
│   ├── clean_split_data.py                    # step 2: validates, cleans and splits the data
│   ├── eda.py                                 # step 3: exploratory table and figure
│   └── fit_evaluate.py                        # step 4: fits and evaluates the models
├── data/
│   ├── raw/                                   # data exactly as downloaded from UCI
│   └── processed/                             # cleaned data and train/test split
├── results/                                   # figures (.png), tables (.csv) and the fitted model
├── analysis/
│   ├── predicting-paid-math-classes.qmd       # report source
│   └── predicting-paid-math-classes.html      # rendered report
└── docs/
    ├── index.html                             # copy of the report, published on GitHub Pages
    └── .nojekyll
```

## Licenses

- The code in this project is licensed under the **MIT License**.
- The report is licensed under the **Creative Commons Attribution-NonCommercial-NoDerivatives 4.0 International License (CC BY-NC-ND 4.0)**.

See [LICENSE.md](LICENSE.md) for the full text of both licenses. The data set is licensed separately by its author under CC BY 4.0.

## AI use statement

We used generative AI in parts of this project. Claude (Anthropic) was used to help draft the README, CODE_OF_CONDUCT, CONTRIBUTING and LICENSE files, and to troubleshoot the renv and uv environment setup. 

The research question, data set choice, analysis code and report were developed by the team. No AI instruction files (such as a `CLAUDE.md`) were used. Issues, pull requests and reviews in this repository were created by team members, not by AI tools.

Example prompts:

- "Update our README for the UCI Student Performance data set, and our repository link."
- "How do I add reticulate to our renv lockfile?"

## References

Cortez, P. (2008). *Student Performance* [Data set]. UCI Machine Learning Repository. <https://doi.org/10.24432/C5TG7T>

Cortez, P., & Silva, A. M. G. (2008). Using data mining to predict secondary school student performance. In *Proceedings of the 5th Annual Future Business Technology Conference* (pp. 5–12). EUROSIS.
