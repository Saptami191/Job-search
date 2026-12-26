import csv
import json
import pytest
from job_scout import Job, filter_jobs, rank_jobs, export_json, export_csv


def test_filter_and_rank():
    a = Job("1", "Engineer", "A", description="Python, SQL")
    b = Job("2", "Engineer", "B", description="Python")
    assert filter_jobs([a, b], skills=["SQL"]) == [a]
    assert rank_jobs([b, a], skills=["Python", "SQL"]) == [(a, 1.0), (b, 0.5)]
    assert filter_jobs([a], skills=["Py"]) == []


def test_exports(tmp_path):
    job = Job("1", "=1+1", "A")
    jp = tmp_path / "jobs.json"
    cp = tmp_path / "jobs.csv"
    export_json([job], jp)
    export_csv([job], cp)
    assert json.loads(jp.read_text())[0]["title"] == "=1+1"
    with cp.open() as stream:
        assert next(csv.DictReader(stream))["title"] == "'=1+1"
    with pytest.raises(FileExistsError):
        export_json([job], jp)
