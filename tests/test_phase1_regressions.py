from job_scout.alerts_ingest import parse_pasted_alert_text
from job_scout.reporter import safe_spreadsheet_value, write_styled_excel
from openpyxl import load_workbook
import pytest


def test_alert_does_not_invent_eligibility():
    job = parse_pasted_alert_text("Engineer\nExample")[0]
    assert job["location"] == "Unknown"
    assert job["eligible_countries"] == ""
    assert job["experience"] == ""


@pytest.mark.parametrize("value", ["=1+1", "+1", "-1", "@SUM(A1)", "  =1+1"])
def test_formula_text_is_escaped(value):
    assert safe_spreadsheet_value(value) == "'" + value


def test_normal_values_preserved():
    assert safe_spreadsheet_value("Python") == "Python"
    assert safe_spreadsheet_value(42) == 42


def test_excel_does_not_create_formula(tmp_path):
    path = tmp_path / "report.xlsx"
    write_styled_excel(path, [{"title": "=1+1", "company": "Example"}])
    workbook = load_workbook(path)
    assert workbook.active["D2"].data_type == "s"
    workbook.close()
