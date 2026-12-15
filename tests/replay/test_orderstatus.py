from __future__ import annotations

import os
from pathlib import Path

import pytest

from digikey import DigikeyApiError, DigikeyClient

CASSETTES = Path(__file__).parent / "cassettes" / "test_orderstatus"

pytestmark = [
    pytest.mark.vcr,
    # Recording needs a sandbox app subscribed to OrderStatus v4 and DIGIKEY_SANDBOX_AUTH_FLOW=authorization_code.
    pytest.mark.skipif(
        not CASSETTES.exists() and not os.getenv("DIGIKEY_SANDBOX_CLIENT_ID"),
        reason="no OrderStatus cassettes recorded yet",
    ),
]

# The sandbox has no example orders: searches come back empty and every sales order id is unknown. These
# tests prove the requests, the authentication and the parsing of an empty result and of an error; the
# SalesOrder model itself is covered by the unit tests.


def test_search_orders(sandbox: DigikeyClient) -> None:
    orders = sandbox.search_orders(start_date="2024-01-01", end_date="2026-01-01", page_size=5)
    assert orders.total_orders is not None
    assert orders.orders is not None


def test_retrieve_unknown_sales_order(sandbox: DigikeyClient) -> None:
    with pytest.raises(DigikeyApiError) as error:
        sandbox.retrieve_sales_order(12345)
    assert error.value.status == 404
