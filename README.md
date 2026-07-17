# Messy Data Cleaner

A small, auditable Python tool for cleaning real-world CSV and Excel exports. It normalizes headers and whitespace, standardizes phone/date/money fields, removes duplicates, and writes a separate issue report instead of silently discarding questionable values.

## Why this exists

Spreadsheet cleanup jobs often look simple until values such as `2026/07/01`, `1 July 2026`, `$1,299.50`, and `unknown` appear in the same column. This project demonstrates a safe automation approach suitable for sales exports, CRM lists, order records, and recurring reports.

## Example

Input:

```csv
Customer Name,Phone,Order Date,Amount
"  Ada   Lovelace ","+1 (555) 123-4567",2026/07/01,"$1,299.50"
Ada Lovelace,+15551234567,2026-07-01,1299.50
Grace Hopper,12,not-a-date,unknown
```

Clean output:

```csv
customer_name,phone,order_date,amount
Ada Lovelace,+15551234567,2026-07-01,1299.5
Grace Hopper,12,not-a-date,unknown
```

The duplicate is removed. Invalid phone, date, and amount values remain visible and are listed in `clean-orders-issues.csv` for human review.

## Install

```bash
python -m pip install -e .
```

## Use

```bash
messy-data-cleaner examples/messy-orders.csv -o clean-orders.xlsx
messy-data-cleaner customers.xlsx -o clean-customers.xlsx --dedupe-by email
messy-data-cleaner workbook.xlsx -o clean.csv --sheet Orders
```

Supported inputs: `.csv`, `.xlsx`, `.xlsm`. Supported outputs: `.csv`, `.xlsx`.

## Cleaning rules

- Headers become lowercase `snake_case`.
- Repeated whitespace is collapsed in text columns.
- Phone punctuation is removed; suspicious lengths are reported.
- Recognizable dates become ISO `YYYY-MM-DD` values.
- Common currency symbols and thousands separators are removed.
- Exact duplicates are removed after normalization, or selected columns can be used with `--dedupe-by`.
- Unparseable values are preserved and recorded in the issue report.

## Privacy and safety

Processing is local and does not make network requests. The tool refuses to overwrite its input. For client work, remove passwords, payment-card data, identity documents, and other unnecessary sensitive fields before sharing files.

## Limitations

Column behavior is inferred from English header keywords. Ambiguous dates follow pandas parsing behavior. Always review the issue report and spot-check critical financial or regulated data.

## Development

```bash
python -m pip install -e '.[dev]'
pytest -q
```

MIT licensed. Contributions and reproducible bug reports are welcome.
