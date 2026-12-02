import pandas as pd

class DataPipeline:
    """A reusable data processing pipeline."""

# ------------------------
# --- public interface ---
# ------------------------
#     
    def __init__(self, filepath):
        self.filepath = filepath
        self.log = []
        self.df = pd.read_csv(filepath)

    def examine_data(self):
        print("Shape:", self.df.shape)
        print("\nHead:\n", self.df.head())
        print("\nDtypes:\n", self.df.dtypes)
        print("\nDescribe:\n", self.df.describe())
        print("\nMissing values:\n", self.df.isnull().sum())

    def tell_shape(self):
        print("Shape:", self.df.shape)

    def head(self, n=10):
        print(self.df.head(n))

    def examine_duplicates(self):
        print("\nDuplicate rows count:", self.df.duplicated().sum())
        print("\nDuplicate rows:\n", self.df[self.df.duplicated()])

    def clean(self):
        self._remove_duplicates()
        self._standardize_text_columns()
        self._normalize_department_names()
        self._normalize_office_locations()
        self._convert_salary_to_numeric()
        self._convert_survey_date_to_datetime()
        self._handle_missing_values()
        self._handle_invalid_values()
        # Add more cleaning steps here as needed
        print("Data cleaned successfully.")

    def print_summary(self):
        print("\nCLEANING SUMMARY")
        print("-" * 40)
        for line in self.log:
            print("•", line)
        print(f"Final shape: {self.df.shape}")

# ------------------------------  
# --- private helper methods ---
# ------------------------------ 

    def _remove_duplicates(self):
        duplicates_count = self.df.duplicated(subset=["employee_id"]).sum()
        self.df = self.df.drop_duplicates(subset=["employee_id"])
        self.log.append(f"Removed {duplicates_count} duplicate rows based on employee_id.")

    def _standardize_text_columns(self):
        # Example implementation for standardizing text columns
        text_columns = ["name", "department", "office_location", "comments"]
        for col in text_columns:
            if col in self.df.columns:
                self.df[col] = self.df[col].str.strip().str.title()
                self.log.append(f"Standardized text in column '{col}'.")

    def _normalize_department_names(self):
        mappings = {
            r"^m.*g$": "Management",
            r"(?i)\b(?:h\.?r\.?(?!\w)|human\s*res\w*)": "Human Resources",
            r"(?i)\bfin(?:ance)?\b": "Finance",
            r"^e.*g$": "Engineering",
            r"^s.*s$": "Sales",
        }
        for pattern, replacement in mappings.items():
            self.df["department"] = self.df["department"].str.replace(pattern, replacement, regex=True)
        self.log.append("Normalized department names.")

    def _normalize_office_locations(self):
        mappings = {
           r"(?i)\b(nyc?|new\s+york)\b": "New York",
           r"(?i)\b(atx|austin)(?:,\s*tx)?\b": "Austin",
           r"(?i)\b(chi|chicago)(?:,\s*il)?\b": "Chicago",
           r"(?i)\b(sea|seattle)(?:,\s*wa)?\b": "Seattle",
           r"(?i)\b(remote|work\s+from\s+home|wfh)\b": "Remote",
        }
        for pattern, replacement in mappings.items():
            self.df["office_location"] = self.df["office_location"].str.replace(pattern, replacement, regex=True)
        self.log.append("Normalized office locations.")

    def _convert_salary_to_numeric(self):
        self.df["salary"] = pd.to_numeric(
            self.df["salary"].astype(str).str.replace(r"[$,\s]", "", regex=True),
            errors="coerce"
        )
        self.log.append(f"Converted salary to numeric.")

    def _convert_survey_date_to_datetime(self):
        mappings = {
        r"^(\d{2})/(\d{2})/(\d{4})$": r"\3-\1-\2",  # MM/DD/YYYY to YYYY-MM-DD
        r"^(\d{2})-(\d{2})-(\d{4})$": r"\3-\2-\1",  # DD-MM-YYYY to YYYY-MM-DD
    }
        s = self.df["survey_date"].astype(str).str.strip()
        for pattern, replacement in mappings.items():
            s = s.str.replace(pattern, replacement, regex=True)
        self.df["survey_date"] = pd.to_datetime(s, format="%Y-%m-%d", errors="coerce")
        self.log.append("Converted survey_date to datetime.")

    def _handle_missing_values(self):
    # Strategy: numeric columns stay NaN (filling would invent data);
    # text columns are filled with "Unknown".
        for col in self.df.columns:
            n = self.df[col].isna().sum()
            if n == 0:
                continue
            if pd.api.types.is_numeric_dtype(self.df[col]):
                self.log.append(f"{col}: {n} missing values left as NaN.")
            else:
                self.df[col] = self.df[col].fillna("Unknown")
                self.log.append(f"{col}: filled {n} missing values with 'Unknown'.")

    def _handle_invalid_values(self):
        neg_salary_count = (self.df["salary"] < 0).sum()
        self.df["salary"] = self.df["salary"].abs()
        self.log.append(f"Converted {neg_salary_count} negative salaries to positive.")

        neg_satisfaction_count = (self.df["satisfaction_score"] < 0).sum()
        self.df["satisfaction_score"] = self.df["satisfaction_score"].abs() # convert negative satisfaction scores to positive
        out_of_range_satisfaction_count = ((self.df["satisfaction_score"] < 1) | (self.df["satisfaction_score"] > 10)).sum() # count how many satisfaction scores are outside the range of 1-10
        self.df["satisfaction_score"] = self.df["satisfaction_score"].where(self.df["satisfaction_score"].between(1, 10))
        self.log.append(f"Converted {neg_satisfaction_count} negative satisfaction values to positive and ensured scores are between 1 and 10. Removed {out_of_range_satisfaction_count} out-of-range satisfaction values.")                            

        invalid_experience_count = ((self.df["years_experience"] < 0) | (self.df["years_experience"] > 50)).sum()  # count how many experience values are less than 0 or greater than 50
        self.df["years_experience"] = self.df["years_experience"].where(self.df["years_experience"].between(0, 50))  # keep only experience values between 0 and 50, set others to NaN
        self.log.append(f"Removed {invalid_experience_count} rows with invalid experience values and set them to NaN.")

"""
## [x] 2. Cleaning Steps (All required)
    [x] Remove duplicate rows (based on employee_id)
    [x] Standardize text columns (strip whitespace, consistent casing)
    [x] Normalize department names (map variations to standard names)
    [x] Normalize office locations (map variations to standard names)
    [x] Convert salary to numeric (remove “$” and commas, handle non-numeric)
    [x] Convert survey_date to datetime (handle multiple formats)
    [x] Handle missing values (document your strategy for each column)
    [x] Remove or fix invalid values (negative salaries, experience > 50, satisfaction  outside 1–10)
    [x] Print a cleaning summary: “Removed X duplicates, fixed Y missing values, ...”
"""