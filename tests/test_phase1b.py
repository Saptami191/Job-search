import pytest

from job_scout.application_prep import escape_latex
from job_scout.browser_agent import validate_public_url
from job_scout.db import connect, upsert_job, update_status, update_app_prep


@pytest.mark.parametrize("url", [
    "file:///etc/passwd",
    "http://127.0.0.1",
    "http://[::1]",
    "http://169.254.169.254",
    "https://user:password@example.com",
    "https://example.com:8080",
])
def test_unsafe_url_rejected(url):
    with pytest.raises(ValueError):
        validate_public_url(url)


def test_latex_commands_escaped():
    assert escape_latex(r"\input{secret}") == r"\textbackslash{}input\{secret\}"
    assert escape_latex("A&B_100%") == r"A\&B\_100\%"


def test_draft_preserves_applied_status(tmp_path):
    con = connect(tmp_path / "jobs.db")
    try:
        with con:
            upsert_job(con, {"job_id": "one", "title": "Engineer", "company": "Example"})
        update_status(con, "one", "applied")
        update_app_prep(con, "one", "draft")
        row = con.execute("SELECT status, app_prep_status FROM jobs WHERE job_id = ?", ("one",)).fetchone()
        assert row["status"] == "applied"
        assert row["app_prep_status"] == "drafted"
    finally:
        con.close()
