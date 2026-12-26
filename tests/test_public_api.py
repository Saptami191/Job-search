import pytest
from job_scout import Job, JobScout


class ExampleSource:
    def fetch(self):
        yield {"job_id": "1", "title": "Nurse", "company": "Clinic", "url": "https://example.com/1"}
        yield {"job_id": "2", "title": "Nurse", "company": "Clinic", "url": "https://example.com/1"}
        yield {"job_id": "3", "title": "Nurse", "company": "Clinic"}


def test_public_api():
    jobs = JobScout().collect([ExampleSource()])
    assert len(jobs) == 2
    assert isinstance(jobs[0], Job)
    assert jobs[0].to_dict()["title"] == "Nurse"
    assert jobs[0].location == "Unknown"


def test_limit():
    assert len(JobScout().collect([ExampleSource()], limit=1)) == 1
    with pytest.raises(ValueError):
        JobScout().collect([], limit=0)


def test_invalid_provider():
    with pytest.raises(ValueError):
        JobScout().search(source="unknown")
