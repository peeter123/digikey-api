"""Replay tests: real DigiKey responses recorded once with vcrpy, replayed offline in CI.

Re-record (needs both apps, see CONTRIBUTING.md)::

    uv run pytest tests/replay --record-mode=rewrite

Product data is recorded from production (public catalog data). Order data comes from the
sandbox, which only returns dummy orders. Secrets and tokens are scrubbed before saving.

DigiKey's sandbox refuses client-credentials tokens, so record the sandbox tests with
``DIGIKEY_SANDBOX_AUTH_FLOW=authorization_code``. Replay never requests a token: it uses a fixed
placeholder, so cassettes replay the same whichever flow recorded them.
"""

from __future__ import annotations

import json
import os
import sys
from typing import Any

import pytest

from digikey import DigikeyClient

REDACTED = "REDACTED"
KEEP_RESPONSE_HEADERS = {"content-type", "x-ratelimit-limit", "x-ratelimit-remaining"}


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    # vcrpy 9 needs Python 3.11+; vcrpy 8 fakes urllib3 headers with a type the generated
    # clients reject. Unit tests still run the generated stack on 3.10.
    if sys.version_info < (3, 11):
        skip = pytest.mark.skip(reason="replay tests need vcrpy 9 (Python 3.11+)")
        for item in items:
            if "replay" in item.path.parts:
                item.add_marker(skip)


def scrub_request(request: Any) -> Any:
    if request.path.endswith("/oauth2/token"):
        request.body = REDACTED
    return request


def scrub_response(response: dict[str, Any]) -> dict[str, Any]:
    response["headers"] = {k: v for k, v in response["headers"].items() if k.lower() in KEEP_RESPONSE_HEADERS}
    body = response["body"].get("string", b"")
    try:
        data = json.loads(body)
    except ValueError:
        return response
    if isinstance(data, dict) and "access_token" in data:
        data.update({k: REDACTED for k in ("access_token", "refresh_token") if k in data})
        response["body"]["string"] = json.dumps(data).encode()
    return response


@pytest.fixture(scope="module")
def vcr_config() -> dict[str, Any]:
    return {
        "filter_headers": [("Authorization", REDACTED), ("X-DIGIKEY-Client-Id", REDACTED), ("User-Agent", None)],
        "before_record_request": scrub_request,
        "before_record_response": scrub_response,
        "decode_compressed_response": True,
        "match_on": ["method", "scheme", "host", "path", "query"],
    }


class ReplayToken:
    """Token provider for replay: the recorded Authorization header is scrubbed, so any value matches."""

    def access_token(self) -> str:
        return REDACTED

    def invalidate(self) -> None:
        pass


def _client(request: pytest.FixtureRequest, prefix: str, sandbox: bool) -> DigikeyClient:
    recording = request.config.getoption("--record-mode") not in (None, "none")
    auth: Any = (os.getenv(f"DIGIKEY_{prefix}_AUTH_FLOW") or "client_credentials") if recording else ReplayToken()
    # Real credentials are only needed when recording; replay works with any value.
    return DigikeyClient(
        os.getenv(f"DIGIKEY_{prefix}_CLIENT_ID") or "replay-client-id",
        os.getenv(f"DIGIKEY_{prefix}_CLIENT_SECRET") or "replay-client-secret",
        sandbox=sandbox,
        auth=auth,
        locale_site="US",
        locale_currency="USD",
    )


@pytest.fixture
def prod(request: pytest.FixtureRequest) -> DigikeyClient:
    return _client(request, "PROD", sandbox=False)


@pytest.fixture
def sandbox(request: pytest.FixtureRequest) -> DigikeyClient:
    return _client(request, "SANDBOX", sandbox=True)
