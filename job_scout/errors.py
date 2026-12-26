"""Shared provider transport with bounded retries and sanitized failures."""
import json
import time
import urllib.request
import urllib.error
from .browser_agent import NoRedirect


class ProviderError(RuntimeError):
    """A provider could not return usable data."""


def fetch_json(url: str, *, provider: str, max_bytes: int):
    opener = urllib.request.build_opener(NoRedirect())
    for attempt in range(3):
        try:
            with opener.open(url, timeout=15) as response:
                raw = response.read(max_bytes + 1)
            if len(raw) > max_bytes:
                raise ProviderError(f"{provider}: response exceeds size limit")
            return json.loads(raw)
        except urllib.error.HTTPError as exc:
            if exc.code not in (500, 502, 503, 504) or attempt == 2:
                raise ProviderError(f"{provider}: HTTP {exc.code}") from None
        except (urllib.error.URLError, TimeoutError):
            if attempt == 2:
                raise ProviderError(f"{provider}: connection failed") from None
        except (ValueError, UnicodeError):
            raise ProviderError(f"{provider}: invalid JSON response") from None
        time.sleep(0.5 * (2 ** attempt))
