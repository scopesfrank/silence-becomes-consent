# Changelog

All notable changes to this case study are documented here.
The format is loosely based on [Keep a Changelog](https://keepachangelog.com/).

## [0.1.0] - 2026-12-13

### Added

- Initial sanitized case study: `docs/case-study.md` (EN) and `docs/case-study.de.md` (DE), covering
  the eight parts - architecture, the unanswered approval request, unauthorized execution, root
  cause analysis, contradictory persistent skills, derived governance rules, technical
  countermeasures, and regression tests with remaining limits.
- `examples/gate.py` - a dependency-free model of the fail-open (buggy) and fail-closed (corrected)
  authorization defaults, plus a four-state gate (BASELINE / OPEN / CLOSED / ERROR).
- `examples/demo.py` - a printable decision table comparing the two defaults.
- `examples/test_gate.py` - 15 regression tests that fail if an unanswered, relayed, unreadable,
  first-run or out-of-scope request is ever authorized.
- Two self-contained diagrams: `docs/diagrams/architecture.svg` and
  `docs/diagrams/consent-timeline.svg`.
- `README.md` (EN) and `README.de.md` (DE), `DISCLAIMER.md`, `SECURITY.md`, MIT `LICENSE`.
- Docs CI: structure/self-check and secret scan.
