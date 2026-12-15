# code-generation Specification

## Purpose

The API clients in `digikey/v4` are generated, never hand-written, from DigiKey's OpenAPI specs committed in the
repository, so a spec change is a reviewable diff and new endpoints and fields arrive without manual porting.

## Requirements

### Requirement: Committed specs are the source
`openapi/specs/<name>.json` SHALL hold the spec of each API in `APIS` of `openapi/generate.py` (`productsearch`
and `orderstatus`), stored as JSON with two-space indentation, UTF-8, LF line endings and a final newline.
`python openapi/generate.py --fetch` SHALL download them from the developer portal's
`/node/<node>/oas-download` URL, sending a portal page of that API as referer.

#### Scenario: Fetch
- **WHEN** `python openapi/generate.py --fetch` runs
- **THEN** each spec file is rewritten in the normalised format and the spec version is printed

### Requirement: Pinned, verified generator
Generation SHALL use openapi-generator-cli at the version pinned in `openapi/generate.py` (7.26.0), with the
`python` generator. The jar SHALL be downloaded once to `.cache/` and checked against the pinned SHA-256; on a
mismatch the jar is deleted and the script exits with an error. The script SHALL use only the Python standard
library, plus Java 11 or newer.

#### Scenario: Tampered jar
- **WHEN** the cached jar's SHA-256 differs from the pinned value
- **THEN** the jar is deleted and `generate.py` exits non-zero without generating

### Requirement: Tolerant enums
Before generation, every `enum` on a model property, or on the items of an array property, SHALL be removed and
its values appended to the property description as "Known values: ...". Responses that contain an enum value
DigiKey added later SHALL still parse.

#### Scenario: New order state
- **WHEN** an OrderStatus response has a status value that is not in the committed spec
- **THEN** the generated model parses it as a string instead of raising a validation error

### Requirement: Deterministic output
Each API SHALL be generated into `digikey/v4/<name>` as package `digikey.v4.<name>`, replacing the folder, without
Markdown files and `py.typed`, and `digikey/v4/__init__.py` SHALL say that the folder is generated. Running the
script twice on the same specs SHALL give byte-identical files.

#### Scenario: Regenerate unchanged specs
- **WHEN** `python openapi/generate.py` runs on a clean checkout
- **THEN** `git status` shows no change under `digikey/v4`

### Requirement: No hand edits
`digikey/v4/**` SHALL NOT be edited by hand. CI SHALL regenerate it from the committed specs and fail when the
result differs from the committed code. Ruff, mypy and coverage SHALL exclude the generated code.

#### Scenario: Hand edit in a pull request
- **WHEN** a pull request changes a file in `digikey/v4` without a matching spec or generator change
- **THEN** the "generated code is up to date" job fails

### Requirement: Spec drift detection
A weekly workflow SHALL fetch the specs, regenerate, and open or update a pull request on the branch
`automation/spec-drift` labelled `spec-drift` when anything changed, then trigger CI on that branch.

#### Scenario: DigiKey adds a field
- **WHEN** DigiKey publishes a spec with a new response field
- **THEN** within a week a pull request shows the spec diff and the regenerated model with the new field

### Requirement: Adding an API
Adding a DigiKey API SHALL take an entry in `APIS` (portal node id and a portal page), a `--fetch` run, wrapper
methods and base path in `digikey/client.py`, tests, and README and CHANGELOG entries, as described in
`openapi/README.md`.

#### Scenario: New entry
- **WHEN** a new entry is added to `APIS` and `generate.py --fetch` runs
- **THEN** `openapi/specs/<name>.json` and `digikey/v4/<name>` are created and the existing APIs are unchanged
