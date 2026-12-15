# Backlog

Ideas and follow-ups not started yet. Each item names who added it and when.

## New APIs

- #32, Marketplace API: candidate for a new API through `APIS` in `openapi/generate.py`. (agent, 2026-12-15)

## DigiKey sandbox

- DigiKey's sandbox issues client-credentials tokens but answers every API call with `403 The supplied client
  credentials are not authorized to perform this request`; the authorization code flow works. The sandbox live
  tests skip on exactly that 403. Report it to DigiKey support; once fixed, the skip stops triggering by itself.
  (agent, 2026-12-15)

## Known gaps

- The OrderStatus replay cassettes cover an empty search and a 404 only: the sandbox has no example orders, and
  production orders would put personal data in the repo. The SalesOrder model is covered by the unit tests.
  (agent, 2026-12-15)
- `.gitattributes` marks `tests/cassettes/**` as generated, but the cassettes live in `tests/replay/cassettes/`, so
  their diffs still show in reviews. (agent, 2026-12-15)
