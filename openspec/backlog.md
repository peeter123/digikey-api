# Backlog

Ideas and follow-ups not started yet. Each item names who added it and when.

## Release 2.0.0

- Merge pull request #58 (`v4-rewrite`, the v4 rewrite) into master. Its CI last ran on 2026-10-26; re-run it
  first. (agent, 2026-12-15)
- Before the first tag, set up the repository for the release automation. None of it exists yet (checked
  2026-12-15): (agent, 2026-12-15)
  - environments `pypi` and `testpypi`, each with a Trusted Publisher on PyPI or TestPyPI for `release.yml`;
  - environment `live` with the secrets `DIGIKEY_PROD_CLIENT_ID`, `DIGIKEY_PROD_CLIENT_SECRET`,
    `DIGIKEY_SANDBOX_CLIENT_ID` and `DIGIKEY_SANDBOX_CLIENT_SECRET`;
  - "Allow auto-merge" and branch protection on master with the CI checks required, which the Dependabot
    auto-merge workflow needs.
- Dry run of the release workflow to TestPyPI, then `v2.0.0rc1`, then date the CHANGELOG section and tag
  `v2.0.0`. (agent, 2026-12-15)
- After merging, run the spec-drift and live workflows by hand once: the specs were downloaded on 2026-10-26.
  (agent, 2026-12-15)

## After the release

- Close the pull requests that 2.0 supersedes (#51, #54, and Dependabot's #57, which bumps the removed
  `requirements-test.txt`) with a thank-you and a link to the release. (agent, 2026-12-15)
- Answer and close the issues 2.0 resolves: #56 (v4), #50 and #33 (headless), #42 (login on every refresh),
  #43 and #45 (storage path), #14 (settings as arguments), #36 and #8 (removed v3 endpoints), #53 (client id
  invalid, now documented). (agent, 2026-12-15)
- #55, search by category: answer with a `KeywordRequest` filter example; maybe a README example.
  (agent, 2026-12-15)
- #32, Marketplace API: candidate for a new API through `APIS` in `openapi/generate.py`. (agent, 2026-12-15)

## Known gaps

- The OrderStatus replay cassettes cover an empty search and a 404 only: the sandbox has no example orders, and
  production orders would put personal data in the repo. The SalesOrder model is covered by the unit tests.
  (agent, 2026-12-15)
