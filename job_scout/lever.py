"""Credential-free discovery from public Lever company boards."""
import json
import re
import urllib.request
from dataclasses import dataclass

from .browser_agent import NoRedirect


@dataclass(frozen=True)
class LeverSource:
    board: str
    role: str = ""
    limit: int = 50
    region: str = "global"

    def fetch(self):
        if not re.fullmatch(r"[a-zA-Z0-9_-]{1,100}", self.board):
            raise ValueError("Invalid Lever board token")
        if self.region not in ("global", "eu") or not 1 <= self.limit <= 100:
            raise ValueError("Invalid region or limit")
        host = "api.eu.lever.co" if self.region == "eu" else "api.lever.co"
        url = f"https://{host}/v0/postings/{self.board}?mode=json"
        opener = urllib.request.build_opener(NoRedirect())
        with opener.open(url, timeout=15) as response:
            raw = response.read(5_000_001)
        if len(raw) > 5_000_000:
            raise ValueError("Board response too large")
        count = 0
        for item in json.loads(raw):
            title = item.get("text") or ""
            if not item.get("id") or not title or self.role.casefold() not in title.casefold():
                continue
            yield {
                "job_id": f"lever:{self.region}:{self.board}:{item['id']}",
                "title": title, "company": self.board,
                "location": (item.get("categories") or {}).get("location") or "Unknown",
                "description": item.get("descriptionPlain") or "",
                "url": item.get("hostedUrl") or "", "source": "Lever",
            }
            count += 1
            if count >= self.limit:
                break
