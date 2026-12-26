"""Pure utilities for working with discovered jobs."""
import csv
import json
import re
from dataclasses import fields
from typing import Iterable
from .api import Job


def filter_jobs(jobs: Iterable[Job], *, role: str = "", location: str = "",
                skills: Iterable[str] = ()) -> list[Job]:
    required = tuple(s.strip().casefold() for s in skills if s.strip())
    return [j for j in jobs if role.casefold() in j.title.casefold()
            and location.casefold() in j.location.casefold()
            and all(_contains(j, s) for s in required)]


def _contains(job: Job, skill: str) -> bool:
    return bool(re.search(r"(?<!\w)" + re.escape(skill) + r"(?!\w)",
                          (job.title + " " + job.description).casefold()))


def rank_jobs(jobs: Iterable[Job], *, skills: Iterable[str]) -> list[tuple[Job, float]]:
    terms = set(s.strip().casefold() for s in skills if s.strip())
    scored = [(j, sum(_contains(j, s) for s in terms) / len(terms) if terms else 0.0)
              for j in jobs]
    return sorted(scored, key=lambda pair: -pair[1])


def export_json(jobs: Iterable[Job], path) -> None:
    with open(path, "x", encoding="utf-8") as stream:
        json.dump([j.to_dict() for j in jobs], stream, ensure_ascii=False, indent=2)


def export_csv(jobs: Iterable[Job], path) -> None:
    with open(path, "x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=[f.name for f in fields(Job)])
        writer.writeheader()
        for job in jobs:
            writer.writerow({k: "'" + v if v.lstrip().startswith(("=", "+", "-", "@")) or v.startswith(("\t", "\r", "\n")) else v
                             for k, v in job.to_dict().items()})
