# 📊 Automated EDA Report Generator (Streamlit + ydata-profiling)

A mini project that lets you upload any CSV or Excel dataset and instantly
generate a rich, interactive exploratory data analysis (EDA) report — no
code required from the end user.

## Features

- Upload **CSV** or **Excel** (.xlsx/.xls) files
- Quick dataset preview with row/column/missing-value/duplicate counts
- Full interactive profiling report via **ydata-profiling**:
  - Variable types, distributions, and descriptive statistics
  - Missing value analysis
  - Correlation matrices (Pearson, Spearman, etc.)
  - Duplicate row detection
  - Automatic data quality "alerts" (skewness, high cardinality, zeros, etc.)
- Toggle between **Minimal** (fast) and **Full** (detailed) report modes
- Option to sample large datasets (first 5,000 rows) for speed
- Download the generated report as a standalone HTML file
- Results are cached, so re-rendering the same dataset is instant

## Project structure

```
profiling_app/
├── app.py              # Main Streamlit application
├── requirements.txt    # Python dependencies
└── README.md           # This file
```

## Setup

1. Create a virtual environment (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate    # On Windows: venv\Scripts\activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run the app:
   ```bash
   streamlit run app.py
   ```

4. Your browser will open automatically at `http://localhost:8501`.
   Upload a dataset from the sidebar and click **"Generate Profiling Report"**.

## How it works

- `pandas` reads the uploaded file into a DataFrame.
- `ydata_profiling.ProfileReport` analyzes the DataFrame and builds an
  HTML report containing statistics, charts, and warnings.
- The report HTML is rendered inline using
  `streamlit.components.v1.html`, and is also offered as a downloadable file.
- `st.cache_data` / `st.cache_resource` avoid recomputing the report on
  every Streamlit rerun (e.g. when you interact with a widget).

## Notes

- For large datasets (100k+ rows), use **Minimal** mode and/or the
  **sampling** option in the sidebar — full correlation and interaction
  analysis can be slow on large data.
- `ydata-profiling` has recently been renamed upstream to
  `fg-data-profiling` (import name `data_profiling`). The classic
  `ydata-profiling` package still works as of this writing but is now in
  maintenance/frozen mode, so keep an eye on the
  [migration guide](https://pypi.org/project/fg-data-profiling/) if you
  plan to maintain this project long-term.

## Example datasets to try

- [Titanic dataset](https://raw.githubusercontent.com/datasciencedojo/datasets/master/titanic.csv)
- Any CSV/Excel export from Kaggle, Google Sheets, or your own data
