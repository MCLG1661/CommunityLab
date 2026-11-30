# Changelog

## 1.0.0 — release candidate (30 November 2026)

### Added
- Explicit local JSON storage backend, with configurable storage directory.
- Windows launcher for independent Cohere execution.
- Regression tests for local persistence, recovery and invalid paths.

### Fixed
- CATP-009 result matching tolerates capitalization and whitespace differences while preserving literal narrative checks.
- History handles failed storage records without assuming a batch field.
- LLM runtime configuration supports the independent execution workflow.

### Validation
- 3,960 tests passed before the local storage integration.
- Seven targeted local storage tests passed after integration.
- The subsequent integrated suite had one AppTest timeout; that test passed in isolation.
- Local functional acceptance with fictitious inputs and live Cohere: three interactions, two stories, seven assets, two saved objects; recovery and editorial decision persistence confirmed by the operator.

### Known limitations
- Independent OCI deployment and multiuser operation remain unvalidated.
- Excessive masking was observed; editorial review is required.
- Commercial rights and provider licensing remain unresolved.

This entry documents a release candidate; it does not assert that a GitHub release has been published.
