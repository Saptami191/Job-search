import io
from unittest.mock import patch
from urllib.error import URLError
import pytest
from job_scout import ProviderError
from job_scout.errors import fetch_json


def test_retry_limit():
    with patch("urllib.request.build_opener") as opener, patch("time.sleep"):
        opener.return_value.open.side_effect = URLError("secret")
        with pytest.raises(ProviderError, match="connection failed"):
            fetch_json("https://example.com", provider="Example", max_bytes=100)
        assert opener.return_value.open.call_count == 3


def test_invalid_json():
    with patch("urllib.request.build_opener") as opener:
        opener.return_value.open.return_value = io.BytesIO(b"invalid")
        with pytest.raises(ProviderError, match="invalid JSON"):
            fetch_json("https://example.com", provider="Example", max_bytes=100)
        assert opener.return_value.open.call_count == 1
