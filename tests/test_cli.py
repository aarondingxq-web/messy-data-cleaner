from pathlib import Path

import pandas as pd

from messy_data_cleaner.cli import main


def test_cli_cleans_csv_without_overwriting_input(tmp_path: Path):
    source = tmp_path / "source.csv"
    output = tmp_path / "clean.csv"
    source.write_text('Customer Name,Amount\n  Ada  ,"$1,000"\n', encoding="utf-8")
    original = source.read_bytes()

    assert main([str(source), "-o", str(output)]) == 0

    assert source.read_bytes() == original
    assert output.exists()
    assert output.with_name("clean-issues.csv").exists()
    result = pd.read_csv(output)
    assert result.loc[0, "customer_name"] == "Ada"
