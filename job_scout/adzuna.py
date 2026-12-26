"""Adzuna search adapter. Credentials are supplied by the user."""
import json
import os
import urllib.parse
import urllib.request
from dataclasses import dataclass


@dataclass(frozen=True)
class AdzunaSource:
    role: str
    country: str
    location: str = ""
    limit: int = 20

    def fetch(self):
        country = self.country.lower()
        if country not in {"au", "at", "be", "br", "ca", "ch", "de", "es", "fr", "gb", "in", "it", "mx", "nl", "nz", "pl", "sg", "us", "za"}:
            raise ValueError("Unsupported Adzuna country code")
        if not self.role.strip() or not 1 <= self.limit <= 50:
            raise ValueError("Provide a role and limit between 1 and 50")
        app_id = os.getenv("ADZUNA_APP_ID")
        app_key = os.getenv("ADZUNA_APP_KEY")
        if not app_id or not app_key:
            raise ValueError("Set ADZUNA_APP_ID and ADZUNA_APP_KEY")
        params = urllib.parse.urlencode({"app_id": app_id, "app_key": app_key,
            "what": self.role, "where": self.location, "results_per_page": self.limit})
        url = f"https://api.adzuna.com/v1/api/jobs/{country}/search/1?{params}"
        try:
            with urllib.request.urlopen(url, timeout=15) as response:
                raw = response.read(2_000_001)
            if len(raw) > 2_000_000:
                raise ValueError("Response too large")
            payload = json.loads(raw)
        except Exception:
            raise RuntimeError("Adzuna request failed; check credentials and connectivity") from None
        for item in payload.get("results", [])[:self.limit]:
            if not item.get("id") or not item.get("title") or not item.get("company", {}).get("display_name"):
                continue
            yield {"job_id": f"adzuna:{country}:{item['id']}", "title": item["title"],
                   "company": item["company"]["display_name"],
                   "location": item.get("location", {}).get("display_name", "Unknown"),
                   "description": item.get("description", ""), "url": item.get("redirect_url", ""),
                   "posted_date": item.get("created", ""), "source": "Adzuna",
                   "eligible_countries": "", "experience": ""}
