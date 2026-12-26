import io
import json
from unittest.mock import patch
import pytest
from job_scout import LeverSource, JobScout


def test_lever_search():
    payload = [{"id": "1", "text": "Software Engineer", "categories": {"location": "Remote"},
                "hostedUrl": "https://jobs.lever.co/example/1", "descriptionPlain": "Python"},
               {"id": "2", "text": "Designer"}]
    with patch("job_scout.lever.urllib.request.build_opener") as opener:
        opener.return_value.open.return_value = io.BytesIO(json.dumps(payload).encode())
        jobs = JobScout().search(source="lever", board="example", role="Engineer")
    assert len(jobs) == 1
    assert jobs[0].source == "Lever"
    assert jobs[0].location == "Remote"


def test_invalid_board():
    with pytest.raises(ValueError):
        list(LeverSource("../invalid").fetch())
