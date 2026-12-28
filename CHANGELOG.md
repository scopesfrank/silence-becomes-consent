# Changelog

All notable changes to this case study are documented here.
The format is loosely based on [Keep a Changelog](https://keepachangelog.com/).

## [Unreleased]

### Changed (anchor validation)

- SECURITY.md and the case study (EN/DE) stated that the repo self-check validates local link targets
  but leaves anchor fragments unchecked. The self-check now resolves every markdown `#fragment`
  against the heading slugs (GitHub slug rule) of its target file, and the three documents say so.
  The earlier CHANGELOG note saying anchor fragments went unchecked describes the state at that time
  and is marked as superseded.

### Changed (fact-check round 2)

- Re-grounded the case study against the **current** canon and sources, which had changed since the
  first draft (the dispatcher script was hardened and the canon restructured). Corrections:
  - §3(a)/§5: the dispatcher script no longer hard-codes the approval-bypass flag - it now rejects
    it; the contradicting instruction remains only in the skill. Instance (a) and section 5 reframed
    accordingly.
  - §6: the "silence is not consent" rule now quotes the canon's current wording; added the
    outright bypass ban.
  - §7(a): freshness is stated as a documented design invariant, not as implemented in the small
    reference gate (which checks membership only).
  - §7(f): scope binding is per-control (not all controls); break-glass checks field presence and
    expiry, not human identity - so "human-gated" is policy, not technical enforcement.
  - §8: corrected the regression-test reference (four not-authorized cases, not "first five");
    replaced the unsupported "TTL-bounded write-ahead" mitigation with the actual reference
    mitigations; the conformance self-test is now cited as the demonstrated `SELFTEST=PASS`.
  - Intro: added an explicit verifiability boundary for private-system claims.
  - README (EN/DE): scoped the "every mechanism is demonstrated" claim to the gate (private-system
    controls are described, not reproduced), and corrected the present-tense "a gate sits in front
    of every consequential action" to the design intent, pointing to the gap in section 3.
  - §7(d)/§8: added the blocklist-bypass residue as an explicit limit (a block is only as strong as
    its coverage).

### Changed (fact-check rounds 3-6, precision)

- §7(a): the fail-closed claim now states what the reference gate actually detects (unreachable
  source or no ids), noting that a partially malformed signal with a valid id is not caught; the
  gate's universality is marked as design intent, and the diagram carries the same caveat.
- §7(f): four-eyes and scope-binding stated at their true strength (recorded-field checks; binding
  only as strong as the supplied hash); break-glass ticket qualified (skipped with `--no-evidence`).
- §8: "red build" claim now names the runner chain (`gates.py` invokes the conformance gate; CI runs
  the runner); CI claims scoped to the default branch; link checking scoped to targets (anchor
  validation was added later, see "Changed (anchor validation)" above); test-evidence claim reworded
  to "generated, not hand-written".
- SECURITY.md: clarified that the redaction rule covers the system under study, not the repo's own
  public authorship.
- README: removed the "known-good" effectiveness claim and the unsupported "mis-record" wording.
- Independent re-review by a second provider: `VERDICT: PASS`.

### Added (architecture context)

- Case study §1a (EN/DE): the deliberate starting point - the fleet was set up maximally open
  (broad capability, no approval prompts, file writes ungated) and then restricted step by step, each
  control doubling as a measurement point. States plainly that the design intent is the operator's
  stated premise, not something the artifacts alone prove.
- `docs/diagrams/restriction-ladder.svg`: the six restriction steps from open-by-design to scoped
  and locked. (Renamed from `confinement-ladder.svg`; the old path was removed - nothing linked
  to it.)
- `docs/hardening-changes.md` / `.de.md`: linked the changes to the restriction sequence.

### Added (hardening breakdown)

- Change 10 (EN/DE) + case study §7(f): the pre-tool-call guard's in-band override was removed on the
  operator's decision - no file an agent can create makes the guard step aside, block messages name
  no recipe, and the guard's new self-test (`tool_guard.py --selftest`) asserts both that the
  mechanism stays absent and that the core blocks still fire (7/7 PASS at removal time).

- `docs/hardening-changes.md` (EN) + `.de.md` (DE): a change-by-change breakdown of the fleet
  hardening since the incident - the named bypass class, each change with what it prevents and why,
  an honest "in force vs. still open" status, and the governing principle in four lines.
- `docs/diagrams/dispatch-pipeline.svg`: the fail-closed dispatch pipeline (authorization record,
  validation, spawn, text-only agent, contract check, wrapper write) with the abort path and the
  regression guard.
- Cross-linked from the README and from section 7 of the case study.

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
