# errors Specification

## Purpose

How failures reach the caller: as exceptions from one hierarchy, never as logged messages and `None` results.

## Requirements

### Requirement: Exception hierarchy
The package SHALL export `DigikeyError` as the base of every error it raises, with the subclasses
`DigikeyAuthError` (getting or refreshing a token failed) and `DigikeyApiError` (the API answered an error
status), and `DigikeyRateLimitError` as a subclass of `DigikeyApiError`. `DigikeyOauthException` SHALL remain as
an alias of `DigikeyAuthError` for 1.x code.

#### Scenario: Catch-all
- **WHEN** a caller catches `DigikeyError`
- **THEN** authentication, API, rate limit and connection errors from the library are all caught

### Requirement: API errors are raised
An error status from the API SHALL raise `DigikeyApiError` with `status`, `detail`, `body` (the raw body) and
`headers`. Its message SHALL be `DigiKey API returned <status>: <detail>`. `detail` SHALL be built from DigiKey's
problem details: `title` and `detail` joined with " - ", plus the `errors` object as JSON when present. When the
body is not JSON, `detail` SHALL be its first 200 characters; when there is no usable body, the HTTP reason, or
"unknown error".

#### Scenario: Problem details
- **WHEN** the API answers 404 with `{"title": "Not Found", "detail": "Product not found"}`
- **THEN** `DigikeyApiError` is raised with `status` 404 and `detail` "Not Found - Product not found"

### Requirement: Rate limit errors
A 429 answer SHALL raise `DigikeyRateLimitError` with `retry_after` taken from the `Retry-After` header as whole
seconds, or `None` when the header is missing or not an integer.

#### Scenario: Too many requests
- **WHEN** the API answers 429 with `Retry-After: 30`
- **THEN** `DigikeyRateLimitError` is raised with `retry_after` 30 and `status` 429

### Requirement: Connection errors
A failure to reach the API (connection refused, timeout, TLS error from urllib3) SHALL raise `DigikeyError` whose
message starts with "Cannot reach the DigiKey API".

#### Scenario: Network down
- **WHEN** urllib3 raises a connection error during a call
- **THEN** `DigikeyError` is raised with the original exception as its cause

### Requirement: Errors are not swallowed
The hand-written layer SHALL NOT catch an error, log it and return `None` or a partial result. The only errors
handled internally are a first 401 (see the client spec), a failed refresh that falls back to a new authorization,
and unreadable token storage (see the authentication spec).

#### Scenario: Unknown product
- **WHEN** `product_details` is called for a product that does not exist
- **THEN** an exception is raised and nothing is returned
