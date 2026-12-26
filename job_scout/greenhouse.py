import json
import re
import urllib.request
from dataclasses import dataclass
from html import unescape

from .browser_agent import NoRedirect


@dataclass(frozen=True)
class GreenhouseSource:
    board: str
    role: str = ""
    limit: int = 50

    def fetch(self):
        if not re.fullmatch(r"[a-zA-Z0-9_-]{1,100}", self.board):
            raise ValueError("Invalid Greenhouse board token")
        if not 1 <= self.limit <= 100:
            raise ValueError("Limit must be between 1 and 100")
        url = f"https://boards-api.greenhouse.io/v1/boards/{self.board}/jobs?content=true"
        opener = urllib.request.build_opener(NoRedirect())
        with opener.open(url, timeout=15) as response:
            raw = response.read(5_000_001)
        if len(raw) > 5_000_000:
            raise ValueError("Board response too large")
        count = 0
        for item in json.loads(raw).get("jobs", []):
            title = item.get("title") or ""
            if not item.get("id") or not title or self.role.casefold() not in title.casefold():
                continue
            yield {
                "job_id": f"greenhouse:{self.board}:{item['id']}",
                "title": title, "company": self.board,
                "location": (item.get("location") or {}).get("name") or "Unknown",
                "description": re.sub(r"<[^>]+>", " ", unescape(item.get("content") or "")),
                "url": item.get("absolute_url") or "",
                "source": "Greenhouse", "posted_date": "",
                "eligible_countries": "", "experience": "",
            }
            count += 1
            if count >= self.limit:
                break
