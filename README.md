# Dataset Intelligence Toolkit

A Python-based data profiling and quality assessment tool that helps users inspect CSV and Excel datasets through an interactive Streamlit dashboard.

## Features

- Upload CSV and Excel datasets
- View dataset dimensions, memory usage and duplicate records
- Identify missing values and calculate missing-value percentages
- Generate column-level statistical profiles
- Detect potential outliers using IQR and Z-score methods
- Explore correlations between numeric columns
- Calculate an explainable dataset quality score
- Download a comprehensive Excel report

## Technology Stack

- Python
- Pandas and NumPy
- SciPy and Scikit-learn
- Matplotlib and Seaborn
- Streamlit
- OpenPyXL
- Pytest

## Project Structure

```text
dataset-intelligence-toolkit/
├── app/
│   └── streamlit_app.py
├── src/
│   ├── __init__.py
│   └── profiler.py
├── tests/
│   └── test_profiler.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation

Clone the repository:

```bash
git clone https://github.com/somasundaraman-r/dataset-intelligence-toolkit.git
cd dataset-intelligence-toolkit
```

Create and activate a virtual environment:

```bash
python -m venv venv
```

Windows PowerShell:

```powershell
venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Run the Application

```bash
streamlit run app/streamlit_app.py
```

Upload a CSV or Excel file through the dashboard to begin dataset analysis.

## Run Tests

```bash
python -m pytest -v
```

## Dataset Quality Score

The toolkit calculates a simple quality score using missing-value and duplicate-row ratios:

`Quality Score = 100 × (1 − Missing Ratio) × (1 − Duplicate Ratio)`

This is an explainable heuristic for dataset inspection, not an industry-standard quality metric.

## Outlier Detection

- **IQR method:** Identifies values outside the interquartile range boundaries.
- **Z-score method:** Identifies values based on their standard deviations from the mean.

## Excel Report

The downloadable workbook contains dataset overview, column profiles, missing-value analysis, duplicate summary, correlation results when available, and outlier analysis.

## Project Status

Functional MVP with an interactive dashboard, Excel report export, and automated tests.