import re
from pathlib import Path

import great_expectations as gx
import pandas as pd
from great_expectations.core.expectation_suite import ExpectationSuite


PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DATA_PATH = PROJECT_ROOT / "data" / "raw" / "patients_raw.csv"


def build_patient_expectation_suite() -> ExpectationSuite:
    """Create a Great Expectations suite for patient data."""
    context = gx.get_context()
    suite_name = "patient_data_suite"

    try:
        suite = context.add_expectation_suite(suite_name)
    except Exception:
        suite = context.get_expectation_suite(suite_name)

    df = pd.read_csv(RAW_DATA_PATH)
    validator = context.sources.pandas_default.read_dataframe(df)
    validator.expect_column_values_to_not_be_null("patient_id")
    validator.expect_column_value_lengths_to_equal(column="cccd", value=12)
    validator.expect_column_values_to_be_between(
        column="ket_qua_xet_nghiem",
        min_value=0,
        max_value=50,
    )
    validator.expect_column_values_to_be_in_set(
        column="benh",
        value_set=["Tiểu đường", "Huyết áp cao", "Tim mạch", "Khỏe mạnh"],
    )
    validator.expect_column_values_to_match_regex(
        column="email",
        regex=r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$",
    )
    validator.expect_column_values_to_be_unique(column="patient_id")
    validator.save_expectation_suite()
    return suite


def validate_anonymized_data(filepath: str) -> dict:
    """Validate anonymized CSV and return compact pass/fail details."""
    df = pd.read_csv(filepath)
    results = {
        "success": True,
        "failed_checks": [],
        "stats": {
            "total_rows": len(df),
            "columns": list(df.columns),
        },
    }

    def fail(message: str) -> None:
        results["success"] = False
        results["failed_checks"].append(message)

    if "cccd" in df.columns:
        cccd_values = df["cccd"].astype(str)
        if not cccd_values.str.fullmatch(r"\d{12}").all():
            fail("cccd must be replaced by 12-digit fake values")

    important_columns = [
        col for col in ["patient_id", "cccd", "so_dien_thoai", "email", "benh"]
        if col in df.columns
    ]
    null_counts = df[important_columns].isnull().sum()
    if null_counts.any():
        fail(f"null values found: {null_counts[null_counts > 0].to_dict()}")

    if RAW_DATA_PATH.exists():
        original_rows = len(pd.read_csv(RAW_DATA_PATH))
        results["stats"]["original_rows"] = original_rows
        if len(df) != original_rows:
            fail(f"row count mismatch: anonymized={len(df)}, original={original_rows}")

    if "email" in df.columns:
        email_regex = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
        invalid_emails = [
            email for email in df["email"].astype(str)
            if not email_regex.fullmatch(email)
        ]
        if invalid_emails:
            fail(f"invalid email values found: {len(invalid_emails)}")

    return results
