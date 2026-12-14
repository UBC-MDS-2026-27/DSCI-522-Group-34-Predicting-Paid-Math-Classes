# Changelog

## Changes in response to Peer Review / TA Feedback

### Shorya Jain

- **Peer review: @Sam-xds** Updated correlation validation in `scripts/clean_split_data.py` to use `drop_first=False`, checking every category level while skipping comparisons between levels of the same feature.
- **Peer review: @Sam-xds** Updated the R package instructions in `CONTRIBUTING.md` to explain explicit `renv` snapshots: update `DESCRIPTION`, run `renv::snapshot()`, and commit both `DESCRIPTION` and `renv.lock`.
- **Peer review: @Sam-xds** Updated Figure 1 to show each weekly study-time group’s sample size alongside its participation rate.
- **Peer review: @Sam-xds** Updated `CONTRIBUTING.md` to explain that the analysis scripts must run before rendering the report.
- **TA review: Milestone 1** Revised the Summary to briefly explain why the research question matters and discuss the importance and limitations of the findings. ([#69](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-34-Repository/pull/69))
- **Peer / TA review: Milestone 1** Improved the Results section with formatted tables and figures, captions, and references in the report text. ([#69](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-34-Repository/pull/69))
- **Peer Review: @demarillacizere** Added the affiliation “UBC Master of Data Science, 2026–27". ([#69](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-34-Repository/pull/69))
- 

### Vikasini Senthilkumar

- [Add contributions here]

### Chengyan (Yan) Zhao

- **Peer review: @lvifeng** Fixed the inconsistent code visibility in the report by adding a global `execute: echo: false` setting in `analysis/predicting-paid-math-classes.qmd`, ensuring that code is hidden in the rendered report. ([#76](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-34-Repository/pull/76))
- **Peer review: @lvifeng** Clarified the origin and purpose of the additional raw data files in `README.md`. Explained that only `student-mat.csv` is required to reproduce the analysis. Updated comments in `scripts/clean_split_data.py` to reference the official UCI dataset documentation. ([#82](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-34-Repository/pull/82))
- **Peer review: @lvifeng** Addressed the incomplete Python dependency list in `README.md` by directing readers to `pyproject.toml` for all direct dependencies and `uv.lock` for exact resolved package versions. ([#77](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-34-Repository/pull/77))

### Arunark Singh

- [Add contributions here]
