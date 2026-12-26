from job_scout.db import connect, upsert_job, update_status


def test_same_url_preserves_application_history(tmp_path):
    con = connect(tmp_path / "jobs.db")
    try:
        job = {"job_id": "first:1", "title": "Nurse", "company": "Clinic", "url": "https://example.com/1"}
        with con:
            assert upsert_job(con, job)
        update_status(con, "first:1", "applied", "Sent resume")
        with con:
            assert not upsert_job(con, dict(job, job_id="second:2"))
            assert upsert_job(con, dict(job, job_id="second:3", url="https://example.com/2"))
        rows = con.execute("SELECT * FROM jobs ORDER BY job_id").fetchall()
        assert len(rows) == 2
        assert rows[0]["status"] == "applied"
        assert rows[0]["human_notes"] == "Sent resume"
    finally:
        con.close()
