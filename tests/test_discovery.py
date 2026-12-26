import io
import json
from unittest.mock import patch

import pytest

from job_scout.adzuna import AdzunaSource
from job_scout.greenhouse import GreenhouseSource


def test_adzuna_normalizes_listing(monkeypatch):
    monkeypatch.setenv("ADZUNA_APP_ID", "test")
    monkeypatch.setenv("ADZUNA_APP_KEY", "test")
    payload = {"results": [{"id": 1, "title": "Accountant", "company": {"display_name": "Example"}}]}
    with patch("urllib.request.build_opener") as opener:
        opener.return_value.open.return_value = io.BytesIO(json.dumps(payload).encode())
        jobs = list(AdzunaSource("Accountant", "gb").fetch())
    assert jobs[0]["job_id"] == "adzuna:gb:1"
    assert jobs[0]["eligible_countries"] == ""


def test_greenhouse_filters_and_normalizes():
    payload = {"jobs": [{"id": 1, "title": "Nurse", "content": "&lt;p&gt;Care&lt;/p&gt;"}, {"id": 2, "title": "Engineer"}]}
    with patch("urllib.request.build_opener") as opener:
        opener.return_value.open.return_value = io.BytesIO(json.dumps(payload).encode())
        jobs = list(GreenhouseSource("clinic", "Nurse").fetch())
    assert len(jobs) == 1
    assert jobs[0]["description"].strip() == "Care"
    assert jobs[0]["location"] == "Unknown"


def test_invalid_board_rejected():
    with pytest.raises(ValueError):
        list(GreenhouseSource("../private").fetch())
