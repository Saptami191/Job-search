import sqlite3

import pytest

from job_scout.sources import CSVSource, AlertSource
from job_scout.db import connect


def test_csv_source(tmp_path):
    path = tmp_path / "jobs.csv"
    path.write_text("title,company,url\nNurse,Clinic,https://example.com/job\n", encoding="utf-8")
    jobs = list(CSVSource(path).fetch())
    assert jobs[0]["title"] == "Nurse"
    assert jobs[0]["job_id"] == "https://example.com/job"


def test_alert_source():
    assert list(AlertSource("Designer\nStudio").fetch())[0]["location"] == "Unknown"


def test_schema_version_and_reopen(tmp_path):
    path = tmp_path / "jobs.db"
    for _ in range(2):
        con = connect(path)
        assert con.execute("PRAGMA user_version").fetchone()[0] == 1
        con.close()


def test_future_schema_rejected(tmp_path):
    path = tmp_path / "jobs.db"
    con = sqlite3.connect(path)
    con.execute("PRAGMA user_version = 99")
    con.close()
    with pytest.raises(RuntimeError):
        connect(path)
