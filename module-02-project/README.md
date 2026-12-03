# Data Pipeline
Cleans, analyzes, and charts a messy employee survey CSV.

## Setup
1. Clone this repo
2. Create virtual environment: `python3 -m venv venv`
3. Activate: `source venv/bin/activate`
4. Install dependencies: `pip install -r requirements.txt`
5. Run: `python3 main.py`
> Expects the input at `data/messy_employee_survey.csv`. Produces `clean_data.csv`, `charts.png`, and a printed analysis summary.