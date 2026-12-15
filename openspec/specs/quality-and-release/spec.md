# quality-and-release Specification

## Purpose

The checks that keep the library releasable with little manual work, and the path from a tag to a PyPI release.

## Requirements

### Requirement: Supported Python versions
The package SHALL require Python 3.10 or newer. The supported versions SHALL be exactly the CI test matrix
(3.10 to 3.14), on Linux and Windows, and the trove classifiers SHALL list the same versions.

#### Scenario: New Python release
- **WHEN** a Python version is added to the CI matrix
- **THEN** its classifier is added in `pyproject.toml` in the same change

### Requirement: Lint and type gate
`uv run ruff check .`, `uv run ruff format --check .` and `uv run mypy` (strict, on the hand-written code) SHALL
report nothing on every pull request and push to master.

#### Scenario: Unformatted file
- **WHEN** a pull request adds a hand-written file that ruff would reformat
- **THEN** the CI lint job fails

### Requirement: Test layers
The test suite SHALL have three layers:
- `tests/unit`: offline, with a fake HTTP layer below urllib3, so the generated clients run for real;
- `tests/replay`: real responses recorded with vcrpy and replayed offline (`--record-mode=none` in CI), skipped
  on Python 3.10 where vcrpy 9 is not available;
- `tests/live`: marked `live`, deselected by default, run only with `DIGIKEY_LIVE=1` and real credentials.

#### Scenario: Default run
- **WHEN** `uv run pytest` runs without credentials or network
- **THEN** unit and replay tests run and pass, and live tests are deselected

### Requirement: Coverage
Coverage of the hand-written code (`digikey/` without `digikey/v4`) SHALL be at least 90%, enforced by
`fail_under` in `pyproject.toml`.

#### Scenario: Untested code
- **WHEN** a change drops coverage of the hand-written code below 90%
- **THEN** `uv run pytest --cov` fails

### Requirement: Scrubbed cassettes
Recording SHALL replace the `Authorization` and `X-DIGIKEY-Client-Id` request headers and the token request body
with `REDACTED`, drop the `User-Agent` header, replace `access_token` and `refresh_token` in token responses,
and keep only the `Content-Type`, `X-RateLimit-Limit` and `X-RateLimit-Remaining` response headers. Product data
SHALL be recorded from production, order data only from the sandbox.

#### Scenario: Recording a token exchange
- **WHEN** a replay test is recorded with real credentials
- **THEN** the cassette contains neither the client id, the secret nor any token

### Requirement: Package check
CI SHALL build the sdist and wheel, run `twine check --strict`, install the wheel in a clean Python 3.10
environment, create a `DigikeyClient`, and fail if `certauth` or `pyopenssl` is installed or the package mentions
`distutils`.

#### Scenario: Dependency regression
- **WHEN** a change makes the wheel pull in `certauth`
- **THEN** the package job fails

### Requirement: Weekly live check
A weekly scheduled workflow SHALL run the live tests against production and sandbox with credentials from the
`live` environment. When a scheduled run fails, it SHALL open an issue labelled `live-api`, or comment on the open
one.

#### Scenario: DigiKey retires an endpoint
- **WHEN** the scheduled live run fails
- **THEN** an open `live-api` issue links to the failing run

### Requirement: Tag-driven release
The version SHALL come from git tags (hatch-vcs). Pushing a tag `v<version>` SHALL build the package, publish it to
PyPI through Trusted Publishing from the `pypi` environment (no stored token), and create a GitHub release. Tags
with `a`, `b` or `rc` SHALL create pre-releases. A manual run SHALL publish to TestPyPI from the `testpypi`
environment instead.

#### Scenario: Dry run
- **WHEN** the release workflow is started by hand
- **THEN** the current commit is published to TestPyPI and no GitHub release is created

### Requirement: Release notes from the changelog
The GitHub release notes SHALL start with the `## [<version>]` section of `CHANGELOG.md` that matches the tag
(pre-release suffix removed), followed by GitHub's generated pull request list. The build SHALL fail when that
section is missing, or when a final version's heading still says "unreleased".

#### Scenario: Undated changelog
- **WHEN** `v2.0.0` is pushed while CHANGELOG.md has `## [2.0.0] - unreleased`
- **THEN** the release workflow fails before publishing

#### Scenario: Release candidate
- **WHEN** `v2.0.0rc1` is pushed and CHANGELOG.md has a `## [2.0.0]` section
- **THEN** 2.0.0rc1 is published to PyPI and the GitHub release is marked as a pre-release

### Requirement: Changelog
Every public API change SHALL get an entry under "Unreleased" in `CHANGELOG.md`, in Keep a Changelog form, and
follow semantic versioning. Breaking changes SHALL be listed under "Breaking changes".

#### Scenario: Removed method
- **WHEN** a pull request removes a public method
- **THEN** CHANGELOG.md lists it under "Breaking changes" and the next release is a major version

### Requirement: Dependency updates
Dependabot SHALL propose updates for uv and GitHub Actions. Patch and minor updates SHALL merge automatically once
the required checks pass; major updates SHALL wait for a maintainer.

#### Scenario: Minor bump
- **WHEN** Dependabot opens a minor update and CI passes
- **THEN** the pull request is squash-merged without manual action
