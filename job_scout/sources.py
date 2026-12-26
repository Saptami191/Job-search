"""Job source adapters return normalized listing dictionaries without writing to storage."""
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable, Protocol

from .alerts_ingest import parse_csv_listings, parse_pasted_alert_text


class JobSource(Protocol):
    def fetch(self) -> Iterable[dict[str, Any]]:
        """Return listings with title, company, job_id and optional metadata."""
        ...


@dataclass(frozen=True)
class CSVSource:
    path: Path

    def fetch(self) -> Iterable[dict[str, Any]]:
        return parse_csv_listings(self.path)


@dataclass(frozen=True)
class AlertSource:
    text: str

    def fetch(self) -> Iterable[dict[str, Any]]:
        return parse_pasted_alert_text(self.text)
