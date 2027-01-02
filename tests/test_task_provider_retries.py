import io
import unittest
from unittest.mock import patch
from urllib.error import HTTPError, URLError

from zenith_engine import tasks


class FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, traceback):
        self.close()


class RetryOpener:
    def __init__(self, outcomes):
        self.outcomes = list(outcomes)
        self.calls = 0

    def open(self, request, timeout):
        self.calls += 1
        outcome = self.outcomes.pop(0)
        if isinstance(outcome, BaseException):
            raise outcome
        return FakeResponse(outcome)


def http_error(status):
    return HTTPError(
        "https://api.crossref.org/works",
        status,
        "transient test response",
        {},
        io.BytesIO(b""),
    )


class ProviderRetryTests(unittest.TestCase):
    def test_transient_http_failure_retries_then_succeeds(self):
        opener = RetryOpener([
            http_error(503),
            b'{"message":{"items":[]}}',
        ])
        with patch.object(tasks.urllib.request, "build_opener", return_value=opener):
            with patch.object(tasks.time, "sleep") as sleep:
                result = tasks._get_json(
                    "https://api.crossref.org/works?rows=1",
                    "api.crossref.org",
                )
        self.assertEqual(result, {"message": {"items": []}})
        self.assertEqual(opener.calls, 2)
        sleep.assert_called_once_with(tasks.PROVIDER_RETRY_BASE_SECONDS)

    def test_non_transient_http_failure_is_not_retried(self):
        opener = RetryOpener([http_error(404), b'{"unexpected":true}'])
        with patch.object(tasks.urllib.request, "build_opener", return_value=opener):
            with patch.object(tasks.time, "sleep") as sleep:
                with self.assertRaises(HTTPError):
                    tasks._get_json(
                        "https://api.crossref.org/works?rows=1",
                        "api.crossref.org",
                    )
        self.assertEqual(opener.calls, 1)
        sleep.assert_not_called()

    def test_network_failure_uses_bounded_attempts(self):
        opener = RetryOpener([
            URLError("temporary network failure"),
            URLError("temporary network failure"),
            URLError("temporary network failure"),
        ])
        with patch.object(tasks.urllib.request, "build_opener", return_value=opener):
            with patch.object(tasks.time, "sleep") as sleep:
                with self.assertRaises(URLError):
                    tasks._get_json(
                        "https://api.crossref.org/works?rows=1",
                        "api.crossref.org",
                    )
        self.assertEqual(opener.calls, tasks.PROVIDER_MAX_ATTEMPTS)
        self.assertEqual(sleep.call_count, tasks.PROVIDER_MAX_ATTEMPTS - 1)


if __name__ == "__main__":
    unittest.main()
