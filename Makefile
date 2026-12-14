# Makefile for the paid mathematics classes analysis.
#
# Run it inside the container:
#   docker compose run --rm analysis-env make all     # run the whole analysis
#   docker compose run --rm analysis-env make clean   # delete everything it made
#   docker compose run --rm analysis-env make test    # run the tests
#
# Every command starts with `uv run`, because our Dockerfile doesn't put the
# uv environment (/opt/venv) first on the PATH.

PYTHON = uv run python
QUARTO = uv run quarto

DATA_URL = https://archive.ics.uci.edu/static/public/320/student+performance.zip
SEED = 522
REPORT = analysis/predicting-paid-math-classes

# The files each step makes
RAW_DATA = data/raw/student-mat.csv
PROCESSED_DATA = data/processed/student_math_clean.csv \
	data/processed/student_math_train.csv \
	data/processed/student_math_test.csv
EDA_RESULTS = results/paid_classes_summary.csv \
	results/studytime_paid_participation.csv \
	results/parent_education_paid_participation.png \
	results/parent_job_paid_participation.png \
	results/studytime_paid_participation.png
MODEL_RESULTS = results/model_cv_results.csv \
	results/model_cv_accuracy.png \
	results/best_model.joblib \
	results/model_test_results.csv \
	results/confusion_matrix.csv \
	results/confusion_matrix.png

# These targets are names for groups of steps, not files
.PHONY: all publish clean test

# Run the whole analysis, from downloading the data to publishing the report
all: publish

# Step 1: download the raw data from the UCI repository
$(RAW_DATA): scripts/download_data.py src/download_data.py
	$(PYTHON) scripts/download_data.py \
		--url $(DATA_URL) \
		--output-file $(RAW_DATA)

# Step 2: validate and clean the raw data, and split it into train and test sets
$(PROCESSED_DATA) &: $(RAW_DATA) scripts/clean_split_data.py src/validate_data.py
	$(PYTHON) scripts/clean_split_data.py \
		--raw-data $(RAW_DATA) \
		--data-to data/processed \
		--seed $(SEED)

# Step 3: summarize and plot the training data
$(EDA_RESULTS) &: data/processed/student_math_train.csv scripts/eda.py
	$(PYTHON) scripts/eda.py \
		--input-data data/processed/student_math_train.csv \
		--results-dir results

# Step 4: select and fit a model, and evaluate it on the test set
$(MODEL_RESULTS) &: data/processed/student_math_train.csv \
		data/processed/student_math_test.csv \
		scripts/fit_evaluate.py src/fit_model.py src/evaluate_model.py
	$(PYTHON) scripts/fit_evaluate.py \
		--train-data data/processed/student_math_train.csv \
		--test-data data/processed/student_math_test.csv \
		--output-dir results \
		--seed $(SEED)

# Step 5: render the report from the tables and figures it shows
$(REPORT).html: $(REPORT).qmd analysis/references.bib data/processed/student_math_train.csv $(EDA_RESULTS) $(MODEL_RESULTS)
	$(QUARTO) render $(REPORT).qmd

# Step 6: publish the report to docs/, which GitHub Pages serves
publish: docs/index.html

docs/index.html: $(REPORT).html
	mkdir -p docs
	cp $(REPORT).html docs/index.html
	touch docs/.nojekyll

# Delete everything the pipeline made, so `make all` starts fresh.
# docs/ is kept: GitHub Pages serves the report from it.
clean:
	rm -f $(RAW_DATA)
	rm -f $(PROCESSED_DATA)
	rm -f $(EDA_RESULTS) $(MODEL_RESULTS)
	rm -f $(REPORT).html
	rm -rf $(REPORT)_files

# Run all the tests
test:
	$(PYTHON) -m pytest