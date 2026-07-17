from __future__ import annotations

import re
from collections.abc import Iterable

import pandas as pd

TEXT_HINTS = ("name", "customer", "client", "status", "note", "remark")
PHONE_HINTS = ("phone", "mobile", "tel")
DATE_HINTS = ("date", "day", "time")
MONEY_HINTS = ("amount", "price", "total", "cost", "revenue", "payment")


def _kind(column: object) -> str:
    name = str(column).strip().lower().replace(" ", "_")
    for kind, hints in (("phone", PHONE_HINTS), ("date", DATE_HINTS), ("money", MONEY_HINTS), ("text", TEXT_HINTS)):
        if any(hint in name for hint in hints):
            return kind
    return "text" if name else "other"


def _clean_text(value: object) -> object:
    if pd.isna(value):
        return value
    return re.sub(r"\s+", " ", str(value)).strip()


def _clean_phone(value: object) -> tuple[object, str | None]:
    if pd.isna(value) or str(value).strip() == "":
        return value, None
    cleaned = re.sub(r"[^0-9+]", "", str(value))
    digits = re.sub(r"\D", "", cleaned)
    if len(digits) < 7 or len(digits) > 15:
        return value, "phone has an unexpected number of digits"
    return cleaned, None


def _clean_date(value: object) -> tuple[object, str | None]:
    if pd.isna(value) or str(value).strip() == "":
        return value, None
    parsed = pd.to_datetime(value, errors="coerce")
    if pd.isna(parsed):
        return value, "date could not be parsed"
    return parsed.date().isoformat(), None


def _clean_money(value: object) -> tuple[object, str | None]:
    if pd.isna(value) or str(value).strip() == "":
        return value, None
    normalized = re.sub(r"[$€£¥￥,\s]", "", str(value))
    normalized = re.sub(r"(?:USD|EUR|GBP|CNY|RMB)$", "", normalized, flags=re.I)
    try:
        return round(float(normalized), 2), None
    except ValueError:
        return value, "money value could not be parsed"


def clean_dataframe(
    frame: pd.DataFrame, dedupe_columns: Iterable[str] | None = None
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return a cleaned copy and a row-level issue report."""
    cleaned = frame.copy(deep=True).astype(object)
    cleaned.columns = [re.sub(r"\s+", "_", str(c).strip().lower()) for c in cleaned.columns]
    issues: list[dict[str, object]] = []

    for column in cleaned.columns:
        kind = _kind(column)
        for index, value in cleaned[column].items():
            if kind == "phone":
                result, error = _clean_phone(value)
            elif kind == "date":
                result, error = _clean_date(value)
            elif kind == "money":
                result, error = _clean_money(value)
            else:
                result, error = _clean_text(value), None
            cleaned.at[index, column] = result
            if error:
                issues.append({"source_row": int(index) + 2, "column": column, "value": value, "issue": error})

    subset = [c.strip().lower().replace(" ", "_") for c in dedupe_columns] if dedupe_columns else list(cleaned.columns)
    unknown = sorted(set(subset) - set(cleaned.columns))
    if unknown:
        raise ValueError(f"Unknown dedupe columns: {', '.join(unknown)}")
    duplicates = cleaned.duplicated(subset=subset, keep="first")
    for index in cleaned.index[duplicates]:
        issues.append({"source_row": int(index) + 2, "column": "", "value": "", "issue": "duplicate row removed"})
    cleaned = cleaned.loc[~duplicates].reset_index(drop=True)
    report = pd.DataFrame(issues, columns=["source_row", "column", "value", "issue"])
    return cleaned, report
