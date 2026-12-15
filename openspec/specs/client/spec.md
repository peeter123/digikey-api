# client Specification

## Purpose

`DigikeyClient` is the public entry point: one object that holds the credentials and settings and exposes one
method per ProductSearch v4 and OrderStatus v4 endpoint, returning the generated pydantic models.

## Requirements

### Requirement: Settings passed as arguments
`DigikeyClient(client_id, client_secret, ...)` SHALL take every setting as an argument: `sandbox` (default false),
`auth`, `storage_path`, `locale_site`, `locale_language`, `locale_currency`, `account_id` and `timeout`
(default 30 seconds). All settings after the two credentials SHALL be keyword-only. Requests SHALL go to
`https://api.digikey.com`, or `https://sandbox-api.digikey.com` when `sandbox` is true, under the base paths
`/products/v4` and `/orderstatus/v4`.

#### Scenario: Sandbox client
- **WHEN** a client is created with `sandbox=True` and `product_details("P5555-ND")` is called
- **THEN** the request goes to `https://sandbox-api.digikey.com/products/v4/search/P5555-ND/productdetails`

### Requirement: Settings from the environment
`DigikeyClient.from_env(**overrides)` SHALL read `DIGIKEY_CLIENT_ID`, `DIGIKEY_CLIENT_SECRET`,
`DIGIKEY_CLIENT_SANDBOX`, `DIGIKEY_AUTH_FLOW`, `DIGIKEY_STORAGE_PATH`, `DIGIKEY_LOCALE_SITE`,
`DIGIKEY_LOCALE_LANGUAGE`, `DIGIKEY_LOCALE_CURRENCY` and `DIGIKEY_ACCOUNT_ID`. Keyword overrides SHALL win over
the environment. Empty variables SHALL count as unset. `DIGIKEY_CLIENT_SANDBOX` SHALL accept `1`, `y`, `yes`,
`t`, `true`, `on` and `0`, `n`, `no`, `f`, `false`, `off` or empty, case-insensitively.

#### Scenario: Missing credentials
- **WHEN** `from_env()` runs without `DIGIKEY_CLIENT_ID` or `DIGIKEY_CLIENT_SECRET`
- **THEN** it raises `DigikeyError` naming both variables

#### Scenario: Invalid boolean
- **WHEN** `DIGIKEY_CLIENT_SANDBOX` is `maybe`
- **THEN** `from_env()` raises `DigikeyError` naming the variable and the value

### Requirement: ProductSearch methods
The client SHALL expose one method per ProductSearch v4 endpoint, each returning the generated model of its
endpoint: `keyword_search`, `product_details`, `product_pricing`, `pricing_options_by_quantity`,
`digi_reel_pricing`, `substitutions`, `recommended_products`, `associations`, `alternate_packaging`, `media`,
`manufacturers`, `categories` and `categories_by_id`.

#### Scenario: Plain keyword
- **WHEN** `keyword_search("CRCW080510K0FKEA")` is called with a string
- **THEN** the request body is a `KeywordRequest` whose `Keywords` is that string

### Requirement: OrderStatus methods
The client SHALL expose `search_orders` and `retrieve_sales_order` for the OrderStatus v4 endpoints, returning
`OrderResponse` and `SalesOrder`.

#### Scenario: Order lookup
- **WHEN** `retrieve_sales_order(12345)` is called
- **THEN** the request goes to `/orderstatus/v4/salesorder/12345` and a `SalesOrder` is returned

### Requirement: Generated API objects stay reachable
The generated API objects SHALL be available as `client.product_search_api` and `client.order_history_api`, for
endpoints the wrapper does not cover.

#### Scenario: Direct call
- **WHEN** a caller uses `client.product_search_api`
- **THEN** it is the `ProductSearchApi` instance the wrapper methods use, configured with the same host

### Requirement: Optional parameters pass through
Optional query parameters SHALL be passed through as keyword arguments with the names of the generated API
methods.

#### Scenario: Optional parameter
- **WHEN** `product_pricing("P5555-ND", in_stock=True)` is called
- **THEN** the request carries the `inStock=true` query parameter

### Requirement: Generated methods are called by keyword
The client SHALL pass every parameter to a generated method by keyword, never by position, because the positional
order follows the spec and is not stable between spec versions.

#### Scenario: Spec reorders parameters
- **WHEN** a regenerated client lists a method's parameters in a different order
- **THEN** every wrapper method still sends the same request

### Requirement: Header parameters from the client settings
Before each call, the client SHALL fill in `X-DIGIKEY-Client-Id`, `X-DIGIKEY-Locale-Site`,
`X-DIGIKEY-Locale-Language`, `X-DIGIKEY-Locale-Currency` and `X-DIGIKEY-Account-Id` from its settings, but only
for parameters the generated method accepts and only when the setting is not `None`. A header parameter passed
explicitly to the method SHALL win.

#### Scenario: Locale headers
- **WHEN** a client with `locale_currency="EUR"` calls `product_details`
- **THEN** the request has the header `X-DIGIKEY-Locale-Currency: EUR`

#### Scenario: Unset setting
- **WHEN** a client without `account_id` calls `search_orders`
- **THEN** the request has no `X-DIGIKEY-Account-Id` header

### Requirement: Request timeout
Every request SHALL use the client's `timeout` unless the call passes `_request_timeout` itself.

#### Scenario: Default timeout
- **WHEN** a client created with `timeout=5` makes a request
- **THEN** the generated method receives `_request_timeout=5`

### Requirement: Rate limit state
After each successful response, `client.rate_limit` SHALL be a `RateLimit(limit, remaining)` read from the
`X-RateLimit-Limit` and `X-RateLimit-Remaining` headers, matched case-insensitively. A missing or non-integer
header SHALL give `None` for that field.

#### Scenario: Headers present
- **WHEN** a response carries `X-RateLimit-Limit: 1000` and `X-RateLimit-Remaining: 998`
- **THEN** `client.rate_limit` equals `RateLimit(limit=1000, remaining=998)`

### Requirement: One retry after a rejected token
When the API answers 401, the client SHALL invalidate the access token, get a new one and retry the call once.
A second 401 SHALL raise `DigikeyApiError`.

#### Scenario: Expired token on the server side
- **WHEN** the first call answers 401 and the retry answers 200
- **THEN** the method returns the parsed response and the token provider was asked for a token twice

### Requirement: User agent
Requests SHALL send the user agent `digikey-api/<version> (+https://github.com/peeter123/digikey-api)`.

#### Scenario: Request headers
- **WHEN** any request is made
- **THEN** its `User-Agent` starts with `digikey-api/` followed by the installed package version
