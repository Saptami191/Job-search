import json
import pytest
from job_scout.onboarding import initialize_profile
from job_scout.guardrails import evaluate_job


def test_global_profile(tmp_path):
    path = tmp_path / "config.json"
    initialize_profile("Accountant", "United Kingdom", "Excel, SQL", 5, path)
    config = json.loads(path.read_text())
    assert config["required_skills"] == ["Excel", "SQL"]
    assert config["experience_max_years"] == 5
    assert not config["require_india_eligibility"]
    assert evaluate_job({"title": "Accountant", "location": "London"}, config)["eligible"]


def test_existing_config_preserved(tmp_path):
    path = tmp_path / "config.json"
    path.write_text("{}")
    with pytest.raises(FileExistsError):
        initialize_profile("Nurse", "Canada", path=path)
    assert path.read_text() == "{}"


def test_invalid_experience(tmp_path):
    with pytest.raises(ValueError):
        initialize_profile("Nurse", "Canada", experience=-1, path=tmp_path / "config.json")
