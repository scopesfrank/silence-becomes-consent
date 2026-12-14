# Disclaimer

This repository is a **sanitized engineering case study**. It describes a real failure class
uncovered in a private fleet of autonomous agents, and the governance rules, technical controls and
regression tests built in response - with every identifying detail removed.

What this is:

- An anonymized reconstruction of a failure mode ("silence treated as consent") and its remediation.
  Claims about the private system that have no artifact in this repository are reported as observed
  behaviour, not as something reproducible from the repository alone.
- A set of illustrative, dependency-free examples (`examples/`) that model both the buggy and the
  fail-closed default so the contrast is executable, not rhetorical.
- A documentation piece: the mechanisms are described as they behaved, and the unresolved parts are
  stated as limits.

What this is **not**:

- Not the production system. No production code, no live configuration, no runtime state.
- No data. No operator name, machine paths, channel or session identifiers, filenames, or
  credentials appear anywhere in this repository.
- No third-party assets. All text and diagrams are original.
- Not a compliance certification. Where the design aligns with regulatory transparency principles,
  that is described as a design alignment, not a claim of conformity.

The examples are pedagogical reconstructions. They are correct for what they demonstrate, but they
are not a drop-in gate implementation for a real system: a production gate also needs state
discipline (idempotency, atomic writes), concurrency handling and an audit trail, as section 8 of
the case study states.

If you are reading this as portfolio material: the point of the case study is the *reasoning* -
how the failure was found, why the obvious mitigations were insufficient, and which controls
actually closed the class. Read `docs/case-study.md`.
