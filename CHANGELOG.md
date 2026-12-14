# Changelog

All notable changes to this case study are documented here.
The format is loosely based on [Keep a Changelog](https://keepachangelog.com/).

## [Unreleased]

### Changed

- README (EN/DE): removed the overclaim that the controls make the failure mode "impossible".
  Reworded to the defensible claim - the goal is a system that **fails closed** on an absent,
  ambiguous or unreadable signal - and pointed to the stated limits. This contradicted section 8.
- Case study (EN/DE), section 3: broadened the definition of "unauthorized execution" to cover
  both actions outside any approval *and* actions routed around a control meant to stop them, and
  reframed instance (b) accordingly (an operator-approved outcome, an absolute runtime block
  bypassed without raising it to a human).
- Case study (EN/DE), section 5: corrected the claim that the contradicting approval-bypass flag
  "is fixed" - the contradiction is still pending reconciliation, since correcting control-bearing
  content is operator-only.
- Case study (EN/DE), section 6: clarified that some cited rules already existed in the canon and
  were reinforced; the silence-is-not-consent block is the incident's direct addition.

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
