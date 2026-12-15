# legacy-functions Specification

## Purpose

Keeps scripts written for digikey-api 1.x running with the fewest edits: the module-level functions still exist,
read the same environment variables and call the v4 APIs through a shared client.

## Requirements

### Requirement: Default client from the environment
`digikey.default_client()` SHALL return a `DigikeyClient` built with `DigikeyClient.from_env()`. It SHALL be reused
between calls and rebuilt when any of the `DIGIKEY_*` variables read by `from_env` has changed.

#### Scenario: Environment changes between calls
- **WHEN** `DIGIKEY_LOCALE_CURRENCY` changes from `USD` to `EUR` between two calls
- **THEN** the second call uses a new client with currency `EUR`

### Requirement: Module-level functions
The package SHALL provide these functions, each delegating to the default client:
- `keyword_search(request=None, *, body=None, **params)`, accepting `body=` as in 1.x and a plain keyword;
- `product_details(product_number, **params)`;
- `digi_reel_pricing(product_number, requested_quantity, **params)`;
- `status_salesorder_id(sales_order_id, **params)`, calling `retrieve_sales_order`;
- `salesorder_history(**params)`, calling `search_orders`.

#### Scenario: 1.x style search
- **WHEN** `digikey.keyword_search(body=KeywordRequest(keywords="10k", limit=5))` is called
- **THEN** it returns the same `KeywordResponse` as `client.keyword_search` with that request

#### Scenario: No request
- **WHEN** `digikey.keyword_search()` is called without a request, keyword or body
- **THEN** `DigikeyError` is raised

### Requirement: Removed 1.x functions stay removed
`suggested_parts`, `manufacturer_product_details` and `batch_product_details` SHALL NOT exist, because v4 has no
equivalent endpoint. The README migration table SHALL name the replacement for each.

#### Scenario: Old function
- **WHEN** a script calls `digikey.batch_product_details`
- **THEN** it fails with `AttributeError`, and the README migration table points to `product_details` per part
