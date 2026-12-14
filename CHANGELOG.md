# Changelog

## Changes in response to Peer Review / TA Feedback

### Shorya Jain

- **Peer review: @Sam-xds** Updated correlation validation in `scripts/clean_split_data.py` to use `drop_first=False`, checking every category level while skipping comparisons between levels of the same feature.([#80](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-34-Predicting-Paid-Math-Classes/pull/80))
- **Peer review: @Sam-xds** Updated the R package instructions in `CONTRIBUTING.md` to explain explicit `renv` snapshots: update `DESCRIPTION`, run `renv::snapshot()`, and commit both `DESCRIPTION` and `renv.lock`.([#80](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-34-Predicting-Paid-Math-Classes/pull/80))
- **Peer review: @Sam-xds** Updated Figure 1 to show each weekly study-time group’s sample size alongside its participation rate.([#80](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-34-Predicting-Paid-Math-Classes/pull/80))
- **Peer review: @Sam-xds** Updated `CONTRIBUTING.md` to explain that the analysis scripts must run before rendering the report.([#80](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-34-Predicting-Paid-Math-Classes/pull/80))
- **TA review: Milestone 1** Revised the Summary to briefly explain why the research question matters and discuss the importance and limitations of the findings. ([#69](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-34-Repository/pull/69))
- **Peer / TA review: Milestone 1** Improved the Results section with formatted tables and figures, captions, and references in the report text. ([#69](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-34-Repository/pull/69))
- **Peer Review: @demarillacizere** Added the affiliation “UBC Master of Data Science, 2026–27". ([#69](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-34-Repository/pull/69))
- 

### Vikasini Senthilkumar

- **Peer review: @cfigue09** Fixed tables showing as plain text with row numbers by removing the R `reticulate` block from the report, so Quarto renders them as HTML tables. ([#89](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-34-Repository/pull/89))
- **Peer review: @cfigue09** Added the missing DOI for Aurini and Davies (2004), and moved all references into a BibTeX file (`analysis/references.bib`) with Quarto citations. ([#89](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-34-Repository/pull/89))
- **TA review: Milestone 1** No release was created for Milestone 1. Created the `0.0.1` release pointing to our Milestone 1 work. ([0.0.1](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-34-Repository/releases/tag/0.0.1))
- - **TA review: Milestone 1** The repository structure in the README was missing the `.gitignore` file. Added it to the structure. ([#100](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-34-Predicting-Paid-Math-Classes/pull/100))
- **TA review: Milestone 3/Peer review: @cfigue09** Some lines in `eda.py` and `fit_evaluate.py` did not follow black style. Formatted all Python code in `scripts/`, `src/` and `tests/` with black. ([#93](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-34-Predicting-Paid-Math-Classes/pull/93))
- **TA review: Milestone 3** The repository name was not relevant to the project topic. Renamed the repository from `DSCI-522-Group-34-Repository` to `DSCI-522-Group-34-Predicting-Paid-Math-Classes`. ([#90](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-34-Predicting-Paid-Math-Classes/issues/90))
- **TA review: Milestone 3** The date was missing from the HTML report. Added `date: last-modified` to the report's YAML header. ([#98](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-34-Predicting-Paid-Math-Classes/pull/98))

### Chengyan (Yan) Zhao

- **Peer review: @lvifeng** Fixed the inconsistent code visibility in the report by adding a global `execute: echo: false` setting in `analysis/predicting-paid-math-classes.qmd`, ensuring that code is hidden in the rendered report. ([#76](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-34-Repository/pull/76))
- **Peer review: @lvifeng** Clarified the origin and purpose of the additional raw data files in `README.md`. Explained that only `student-mat.csv` is required to reproduce the analysis. Updated comments in `scripts/clean_split_data.py` to reference the official UCI dataset documentation. ([#82](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-34-Repository/pull/82))
- **Peer review: @lvifeng** Addressed the incomplete Python dependency list in `README.md` by directing readers to `pyproject.toml` for all direct dependencies and `uv.lock` for exact resolved package versions. ([#77](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-34-Repository/pull/77))

### Arunark Singh

- **Peer review: @demarillacizere** The EDA only explored weekly study time, although the research question is about family background. Added two figures showing paid class participation by parents' education and occupation in `scripts/eda.py`, and discussed them in the EDA section of the report. ([#94](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-34-Predicting-Paid-Math-Classes/pull/94))
- **Peer review: @demarillacizere** The Introduction was one long paragraph. Split it into five shorter paragraphs (background, related research, research question, data, and variables and scope) in `analysis/predicting-paid-math-classes.qmd`, and fixed its last sentence, which was cut off. ([#94](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-34-Predicting-Paid-Math-Classes/pull/94))
- **Peer review: @demarillacizere** The download script re-downloaded the data and overwrote the existing file every time it ran. The analysis now runs through the `Makefile`, which only runs the download step when `data/raw/student-mat.csv` is missing or the download script has changed, so the data is no longer downloaded or replaced unnecessarily. ([#88](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-34-Predicting-Paid-Math-Classes/pull/88))
