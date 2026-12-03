import pandas as pd
import matplotlib.pyplot as plt
from pprint import pprint

class DataPipeline:
    """A reusable data processing pipeline."""

# ------------------------
# --- public interface ---
# ------------------------
#     
    def __init__(self, filepath):
        """Load the raw data from a CSV file."""
        self.filepath = filepath
        self.log = []
        self.df = pd.DataFrame()
        try:
            self.df = pd.read_csv(filepath)
        except FileNotFoundError:
            print(f"Error: file not found: {filepath}")
        except pd.errors.EmptyDataError:
            print(f"Error: {filepath} is empty.")
        except Exception as e:
            print(f"Error: could not read {filepath}: {e}")

    def examine_data(self):
        """Examine the DataFrame: shape, head, dtypes, describe, missing values."""
        print("Shape:", self.df.shape)
        print("\nHead:\n", self.df.head())
        print("\nDtypes:\n", self.df.dtypes)
        print("\nDescribe:\n", self.df.describe())
        print("\nMissing values:\n", self.df.isnull().sum())

    def examine_duplicates(self):
        """Examine duplicate rows in the DataFrame."""
        print("\nDuplicate rows count:", self.df.duplicated().sum())
        print("\nDuplicate rows:\n", self.df[self.df.duplicated()])

    def clean(self):
        """Run all cleaning steps. Returns self for chaining."""
        steps = [
            self._remove_duplicates,
            self._standardize_text_columns,
            self._normalize_department_names,
            self._normalize_office_locations,
            self._convert_salary_to_numeric,
            self._convert_survey_date_to_datetime,
            self._handle_missing_values,
            self._handle_invalid_values,
        ]
        for step in steps:
            try:
                step()
            except Exception as e:
                print(f"Warning: {step.__name__} failed ({e}). Continuing.")
                self.log.append(f"{step.__name__} failed: {e}")
        print("Data cleaning finished.")

    def print_summary(self):
        """Print a summary of the cleaning process and the final shape of the DataFrame."""
        print("\nCLEANING SUMMARY")
        print("-" * 40)
        for line in self.log:
            print("•", line)
        print(f"\nFinal shape: {self.df.shape}")

    def analyze(self):
        """Perform analysis and return a summary dictionary."""
        df = self.df
        try:
            summary = {
                "average_salary_by_department": df.groupby("department")["salary"].mean().round(2).to_dict(),
                "average_satisfaction_by_department": df.groupby("department")["satisfaction_score"].mean().round(2).to_dict(),
                "headcount_by_office_location": df.groupby("office_location")["employee_id"].count().to_dict(),
                "correlation_experience_salary": df["years_experience"].corr(df["salary"]).round(3),
                "correlation_experience_satisfaction": df["years_experience"].corr(df["satisfaction_score"]).round(3),
            }
        except Exception as e:
            print(f"Warning: analysis failed ({e}). Returning empty summary.")
            summary = {}
        return summary

    def visualize(self, results, output_path="output/charts.png"):
        """Generate and save visualizations."""
        try:
            fig, axes = plt.subplots(1, 2, figsize=(15, 5))
            # Chart 1: bar, average salary by department
            avg_salary = pd.Series(results["average_salary_by_department"]).sort_values()
            axes[0].bar(avg_salary.index, avg_salary.values, color="steelblue", edgecolor="black")
            axes[0].set_title("Average Salary by Department")
            axes[0].set_xlabel("Department")
            axes[0].set_ylabel("Average Salary ($)")

            # Chart 2: histogram, salary distribution
            axes[1].hist(self.df["salary"].dropna(), bins=15, color="steelblue", edgecolor="black")
            axes[1].set_title("Salary Distribution")
            axes[1].set_xlabel("Salary ($)")
            axes[1].set_ylabel("Number of Employees")

            plt.tight_layout()
            plt.savefig(output_path, dpi=150)
            plt.close()
            print(f"\nSaved charts to {output_path}")
        except Exception as e:
            print(f"Warning: visualization failed ({e}).")
            plt.close("all")

    def export(self, output_path="output/cleaned_data.csv"):
        """Export the cleaned data to a new CSV file."""
        try:
            self.df.to_csv(output_path, index=False)
            print(f"\nExported cleaned data to {output_path}")
        except Exception as e:
            print(f"Warning: export failed ({e}).")
    
    def run(self):
        """Execute the full pipeline: clean → analyze → visualize → export."""
        if self.df.empty:
            print("No data loaded. Pipeline stopped.")
            return {}

        self.clean()
        self.export()
        self.print_summary()

        results = self.analyze()
        if results:
            self.visualize(results)
        return results
    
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
            r"(?i)^m.*g$": "Marketing",
            r"(?i)\b(?:h\.?r\.?(?!\w)|human\s*res\w*)": "Human Resources",
            r"(?i)\bfin(?:ance)?\b": "Finance",
            r"(?i)^e.*g$": "Engineering",
            r"(?i)^s.*s$": "Sales",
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