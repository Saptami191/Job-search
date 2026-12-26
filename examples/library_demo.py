"""Run after installing job-scout-saptami191>=0.2.0."""
from job_scout import JobScout, filter_jobs, rank_jobs


class DemoSource:
    def fetch(self):
        yield {"job_id": "demo:1", "title": "Backend Engineer", "company": "Demo A",
               "description": "Python SQL Docker", "location": "Remote"}
        yield {"job_id": "demo:2", "title": "Backend Engineer", "company": "Demo B",
               "description": "Python", "location": "Remote"}


if __name__ == "__main__":
    jobs = JobScout().collect([DemoSource()])
    matches = filter_jobs(jobs, skills=["Python"])
    for job, score in rank_jobs(matches, skills=["Python", "SQL", "Docker"]):
        print(f"{job.title} | {job.company} | {score:.0%} skill coverage")
