"""Run against installed v0.2.0; no credentials needed for public boards."""
import argparse
import json
import time
from importlib.metadata import version
from job_scout import JobScout, rank_jobs

parser = argparse.ArgumentParser()
parser.add_argument("--greenhouse", action="append", default=[])
parser.add_argument("--lever", action="append", default=[])
parser.add_argument("--role", default="Engineer")
parser.add_argument("--skills", nargs="*", default=["Python", "SQL"])
args = parser.parse_args()
assert version("job-scout-saptami191") == "0.2.0"
scout = JobScout()
results = []
for provider, boards in (("greenhouse", args.greenhouse), ("lever", args.lever)):
    for board in boards:
        start = time.monotonic()
        try:
            jobs = scout.search(source=provider, board=board, role=args.role, limit=50)
            ranked = rank_jobs(jobs, skills=args.skills)
            results.append({"provider": provider, "board": board,
                            "seconds": round(time.monotonic()-start, 3),
                            "count": len(jobs), "unique_urls": len({j.url for j in jobs if j.url}),
                            "top_results": [{"title": j.title, "url": j.url, "score": s}
                                            for j, s in ranked[:20]]})
        except Exception as exc:
            results.append({"provider": provider, "board": board, "error_type": type(exc).__name__,
                            "seconds": round(time.monotonic()-start, 3)})
print(json.dumps(results, indent=2))
