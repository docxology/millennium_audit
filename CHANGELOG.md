# Changelog

All notable changes to this project are documented in this file.

## [Unreleased]

### Added

- Docxology public-repository standard surfaces: documentation index, repository
  standard, verification guide, guides, manuscript config/files, curated API
  index, release notes, standard renderer/versioning/compliance checks, and
  repository-standard tests.
- `compliance_profile.yaml` documenting the local Python audit layout and the
  local-validation note for repositories with Actions disabled.

### Fixed

- Align the methodology, claim ledger and facts registry with the 47
  declarations counted in the published archive. Preserve the September
  scan of 41 separately and add an inventory check and refresh command.
- Aligned the `CITATION.cff` version on package version 1.0.0 and documented
  the paper edition (`1.0.0`) consistently in the manuscript configuration.

## [1.0.0] - 2026-09-01

### Added

- Initial forensic audit of the MillenniumLean Clay-proof package, findings
  F01-F14, and the reproducible audit reader.

### Added (release engineering)

- SHA-pinned CI workflow running the source audit, quotation check, and the
  audit test suite.
- Complete package metadata in `pyproject.toml`: build system, MIT license,
  authors, and project URLs matching `CITATION.cff`.
- This changelog.
