"""Public library interface; discovery does not persist or submit applications."""
from dataclasses import dataclass, asdict
from typing import Iterable, Mapping, Any

from .sources import JobSource
from .greenhouse import GreenhouseSource
from .lever import LeverSource
from .adzuna import AdzunaSource


@dataclass(frozen=True)
class Job:
    job_id: str
    title: str
    company: str
    url: str = ""
    location: str = "Unknown"
    description: str = ""
    source: str = ""
    posted_date: str = ""
    eligible_countries: str = ""
    experience: str = ""
    salary: str = ""

    @classmethod
    def from_mapping(cls, row: Mapping[str, Any]) -> "Job":
        values = {key: str(row.get(key) or "").strip() for key in cls.__dataclass_fields__}
        values["location"] = values["location"] or "Unknown"
        if not all(values[key] for key in ("job_id", "title", "company")):
            raise ValueError("Listing requires job_id, title and company")
        return cls(**values)

    def to_dict(self) -> dict[str, str]:
        return asdict(self)


class JobScout:
    """Discover listings from built-in or user-defined source adapters."""

    def collect(self, sources: Iterable[JobSource], *, limit: int = 50) -> list[Job]:
        if not isinstance(limit, int) or isinstance(limit, bool) or limit < 1:
            raise ValueError("limit must be a positive integer")
        jobs: list[Job] = []
        ids: set[str] = set()
        urls: set[str] = set()
        for source in sources:
            for row in source.fetch():
                job = Job.from_mapping(row)
                url = job.url if job.url.startswith(("http://", "https://")) else ""
                if job.job_id in ids or (url and url in urls):
                    continue
                ids.add(job.job_id)
                if url:
                    urls.add(url)
                jobs.append(job)
                if len(jobs) >= limit:
                    return jobs
        return jobs

    def search(self, *, role: str = "", country: str = "", board: str = "",
               source: str = "greenhouse", location: str = "", limit: int = 20) -> list[Job]:
        if source == "greenhouse":
            if country or location:
                raise ValueError("Greenhouse search does not support country or location filters")
            adapter = GreenhouseSource(board, role, limit)
        elif source == "lever":
            if country or location:
                raise ValueError("Lever search does not support country or location filters")
            adapter = LeverSource(board, role, limit)
        elif source == "adzuna":
            adapter = AdzunaSource(role, country, location, limit)
        else:
            raise ValueError("Unknown source; use greenhouse, lever or adzuna")
        return self.collect([adapter], limit=limit)
