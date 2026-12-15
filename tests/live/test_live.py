"""Smoke tests against the real DigiKey API, run weekly by .github/workflows/live.yml.

They catch API changes the recorded cassettes cannot. Run locally with::

    DIGIKEY_LIVE=1 uv run pytest -m live
"""

from __future__ import annotations

import os
from collections.abc import Callable
from typing import TypeVar

import pytest

from digikey import DigikeyApiError, DigikeyClient

T = TypeVar("T")

pytestmark = [
    pytest.mark.live,
    pytest.mark.skipif(os.getenv("DIGIKEY_LIVE") != "1", reason="set DIGIKEY_LIVE=1 to call the real API"),
]


def client(prefix: str, sandbox: bool) -> DigikeyClient:
    client_id = os.getenv(f"DIGIKEY_{prefix}_CLIENT_ID")
    client_secret = os.getenv(f"DIGIKEY_{prefix}_CLIENT_SECRET")
    if not client_id or not client_secret:
        pytest.skip(f"DIGIKEY_{prefix}_CLIENT_ID / _SECRET not set")
    return DigikeyClient(client_id, client_secret, sandbox=sandbox)


def sandbox_call(call: Callable[[], T]) -> T:
    """Run a sandbox call; skip when the sandbox refuses client-credentials tokens, as it does since 2026-12."""
    try:
        return call()
    except DigikeyApiError as e:
        if e.status == 403 and "client credentials are not authorized" in e.detail:
            pytest.skip("DigiKey's sandbox refuses client-credentials tokens (403); it accepts authorization_code")
        raise


def test_production_product_search() -> None:
    prod = client("PROD", sandbox=False)
    found = prod.keyword_search("LM358")
    assert found.products
    details = prod.product_details("296-6501-1-ND")
    assert details.product is not None and details.product.manufacturer_product_number
    assert prod.rate_limit.remaining is None or prod.rate_limit.remaining >= 0


def test_sandbox_product_search() -> None:
    sandbox = client("SANDBOX", sandbox=True)
    assert sandbox_call(lambda: sandbox.keyword_search("LM358")).products is not None


def test_sandbox_order_history() -> None:
    sandbox = client("SANDBOX", sandbox=True)
    assert sandbox_call(lambda: sandbox.search_orders(page_size=1)) is not None
