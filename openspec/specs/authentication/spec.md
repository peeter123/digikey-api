# authentication Specification

## Purpose

OAuth2 token providers that give `DigikeyClient` a valid access token: the 2-legged client credentials flow for
scripts and servers, and the 3-legged authorization code flow, in a browser or by pasting the redirect URL, for
data tied to a DigiKey account.

## Requirements

### Requirement: Flow selection
The `auth` argument SHALL accept `"client_credentials"` (the default), `"authorization_code"`,
`"authorization_code_manual"` or any object with `access_token() -> str` and `invalidate() -> None` (the
`TokenProvider` protocol). Any other string SHALL raise `DigikeyAuthError` that lists the valid names.

#### Scenario: Custom provider
- **WHEN** a client is created with `auth=provider` where `provider` implements `TokenProvider`
- **THEN** every request uses `provider.access_token()` as bearer token

#### Scenario: Unknown flow
- **WHEN** a client is created with `auth="password"`
- **THEN** `DigikeyAuthError` is raised

### Requirement: Credentials required
Both token providers SHALL raise `DigikeyAuthError` when the client id or the client secret is empty.

#### Scenario: Empty secret
- **WHEN** `ClientCredentialsAuth("id", "")` is created
- **THEN** `DigikeyAuthError` is raised

### Requirement: Client credentials flow
`ClientCredentialsAuth` SHALL request a token with `grant_type=client_credentials` from `/v1/oauth2/token` on
the production or sandbox host, keep it in memory, and request a new one only when it is within 60 seconds of
expiry or was invalidated. It SHALL write nothing to disk.

#### Scenario: Token reuse
- **WHEN** `access_token()` is called twice within the token's lifetime
- **THEN** only one token request is made

#### Scenario: Invalidated token
- **WHEN** `invalidate()` is called and then `access_token()`
- **THEN** a new token is requested

### Requirement: Token storage location
`AuthorizationCodeAuth` SHALL keep its token in `token_storage.json`, or `token_storage_sandbox.json` for the
sandbox, in `storage_path`. `storage_path` defaults to the user cache directory for `digikey-api`, expands `~`
and is created when missing.

#### Scenario: Missing directory
- **WHEN** `storage_path` points to a directory that does not exist and a token is obtained
- **THEN** the directory is created and the token file is written in it

#### Scenario: Sandbox and production apart
- **WHEN** a sandbox provider and a production provider share one `storage_path`
- **THEN** each reads and writes its own file

### Requirement: Token file format
The token file SHALL hold `access_token`, `expires` (epoch seconds) and `refresh_token`, the layout of
digikey-api 1.x, and SHALL be written atomically through a temporary file with mode 0600. An unreadable or
malformed file SHALL be ignored with a warning, as if there were no stored token.

#### Scenario: Malformed file
- **WHEN** the token file holds invalid JSON
- **THEN** a warning is logged and the provider starts a new authorization

#### Scenario: Token file from 1.x
- **WHEN** `storage_path` holds a `token_storage.json` written by digikey-api 1.x with a valid access token
- **THEN** `access_token()` returns it without any network request

### Requirement: Refresh with token rotation
When the stored access token has expired and a refresh token exists, the provider SHALL request a new token with
`grant_type=refresh_token` and save it. When the response has no refresh token, the old refresh token SHALL be
kept. When the refresh fails, the provider SHALL log a warning and start a new authorization.

#### Scenario: Rotated refresh token
- **WHEN** a refresh response carries a new refresh token
- **THEN** the saved file holds the new refresh token

#### Scenario: Refresh rejected
- **WHEN** the token endpoint refuses the refresh token
- **THEN** the provider runs the authorization step and saves the token it gets from it

### Requirement: Browser authorization
Without `manual`, the provider SHALL open the authorization URL (`/v1/oauth2/authorize` with `client_id`,
`response_type=code` and `redirect_uri`) in a browser and receive the code on a one-shot local HTTPS server at
the redirect URI, by default `https://localhost:8139/digikey_callback`. The server SHALL use a throw-away
self-signed certificate made with `cryptography`.

#### Scenario: Callback with a code
- **WHEN** the browser is redirected to the callback URL with `?code=abc`
- **THEN** the provider exchanges `abc` with `grant_type=authorization_code` and saves the token

### Requirement: Browser authorization failures
The callback server SHALL stop after `callback_timeout` seconds (default 300) and then raise `DigikeyAuthError`. A
callback that carries an error instead of a code SHALL raise `DigikeyAuthError` with DigiKey's error description.

#### Scenario: No callback
- **WHEN** no callback arrives within `callback_timeout`
- **THEN** `DigikeyAuthError` is raised and the local server is closed

#### Scenario: Denied in the browser
- **WHEN** the callback URL carries `error=access_denied` and no code
- **THEN** `DigikeyAuthError` is raised and the browser page says that authorization failed

### Requirement: Manual authorization for headless machines
With `manual=True` (`auth="authorization_code_manual"`), the provider SHALL print the authorization URL and read
the redirected URL from the prompt. It SHALL accept a full redirect URL, a query string or a bare code.

#### Scenario: Pasted redirect URL
- **WHEN** the user pastes `https://localhost:8139/digikey_callback?code=abc`
- **THEN** the code `abc` is exchanged for a token without starting a local server

#### Scenario: Pasted error
- **WHEN** the pasted URL has `error_description=Access denied` and no code
- **THEN** `DigikeyAuthError` is raised with "Access denied" in its message

### Requirement: Token endpoint errors
A token request that fails on the network or answers a non-success status SHALL raise `DigikeyAuthError` with
the grant type, the status and DigiKey's error description. A success response without `access_token` or
`expires_in` SHALL raise `DigikeyAuthError`.

#### Scenario: Refused client credentials
- **WHEN** the token endpoint answers 401 with `{"error_description": "Invalid client"}`
- **THEN** `DigikeyAuthError` is raised and its message contains "client_credentials", "401" and "Invalid client"

### Requirement: Thread safety
Each token provider SHALL serialise token requests with a lock, so concurrent callers share one token request.

#### Scenario: Concurrent first calls
- **WHEN** several threads call `access_token()` on a new `ClientCredentialsAuth` at once
- **THEN** one token request is made and all threads get the same token

### Requirement: Tokens are never logged
Log messages SHALL NOT contain access tokens, refresh tokens, client secrets or authorization codes. Debug logs
may name the grant type and the token's expiry time.

#### Scenario: Debug logging
- **WHEN** logging is at DEBUG and a token is obtained and refreshed
- **THEN** no log record contains the token, refresh token or secret values
