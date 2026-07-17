import pandas as pd
import pytest

from messy_data_cleaner import clean_dataframe


def test_cleans_common_fields_and_reports_invalid_values():
    source = pd.DataFrame({
        " Customer Name ": ["  Ada   Lovelace ", "Ada Lovelace", "Grace Hopper"],
        "Phone": ["+1 (555) 123-4567", "+15551234567", "12"],
        "Order Date": ["2026/07/01", "2026-07-01", "not-a-date"],
        "Amount": ["$1,299.50", "1299.50", "unknown"],
    })

    cleaned, issues = clean_dataframe(source)

    assert list(cleaned.columns) == ["customer_name", "phone", "order_date", "amount"]
    assert cleaned.loc[0].to_dict() == {
        "customer_name": "Ada Lovelace", "phone": "+15551234567",
        "order_date": "2026-07-01", "amount": 1299.5,
    }
    assert len(cleaned) == 2
    assert set(issues["issue"]) == {
        "duplicate row removed", "phone has an unexpected number of digits",
        "date could not be parsed", "money value could not be parsed",
    }
    assert source.iloc[0, 0] == "  Ada   Lovelace "


def test_deduplicates_using_selected_columns():
    source = pd.DataFrame({"Email": ["a@example.com", "a@example.com"], "Amount": [10, 20]})
    cleaned, issues = clean_dataframe(source, dedupe_columns=["email"])
    assert len(cleaned) == 1
    assert issues.iloc[0]["issue"] == "duplicate row removed"


def test_rejects_unknown_dedupe_column():
    with pytest.raises(ValueError, match="Unknown dedupe columns"):
        clean_dataframe(pd.DataFrame({"name": ["A"]}), ["email"])
