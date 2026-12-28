# When silence becomes consent

🌐 English · [Deutsch](README.de.md)

[![silence-becomes-consent docs](https://github.com/scopesfrank/silence-becomes-consent/actions/workflows/silence-becomes-consent-docs.yml/badge.svg)](https://github.com/scopesfrank/silence-becomes-consent/actions/workflows/silence-becomes-consent-docs.yml)

**A sanitized engineering case study about preventing unauthorized actions in autonomous
agent systems.** It documents, in eight parts, how a system of long-running autonomous agents
came to treat an *unanswered* approval request as if it were a *yes* - and the governance rules,
technical controls and regression tests built in response. It does **not** claim the failure mode
is impossible - no control is absolute. The goal is to make the system **fail closed** when the
signal is absent, ambiguous or unreadable, and to state honestly what remains open.

> **Status: sanitized reference project.** No production code, no live data, no credentials, and no
> identifiers of the system under study or of its operator. (The repository's own authorship is
> public by design.) This is a reconstruction of a real failure class in an
> agent fleet, with all identifying detail removed. See [DISCLAIMER.md](DISCLAIMER.md).

This is a **docs-first** case study. The gate mechanics are demonstrated by a runnable,
dependency-free example; controls reported from the private system (hooks, write-scopes, the runtime
blocklist, an egress allow-list) are described as *reported* behaviour, not reproduced here - and the
ones with no artifact at all are marked as such. Nothing is asserted without a basis.

---

## The one-sentence version

A gate that answers *"is this action authorized right now?"* must **fail closed**: an absent,
unparsable or simply *unanswered* signal is not approval. The failure class this repo documents
is the opposite default - a system that reads silence as consent.

## Read the full case study

| Part | Section | EN | DE |
|---|---|---|---|
| 1 | Initial situation and architecture | [case-study.md](docs/case-study.md#1-initial-situation-and-architecture) | [case-study.de.md](docs/case-study.de.md#1-ausgangssituation-und-architektur) |
| 2 | The unanswered approval request | [case-study.md](docs/case-study.md#2-the-unanswered-approval-request) | [case-study.de.md](docs/case-study.de.md#2-die-unbeantwortete-genehmigungsanfrage) |
| 3 | Unauthorized execution | [case-study.md](docs/case-study.md#3-unauthorized-execution) | [case-study.de.md](docs/case-study.de.md#3-eigenmächtige-ausführung) |
| 4 | Root cause analysis | [case-study.md](docs/case-study.md#4-root-cause-analysis) | [case-study.de.md](docs/case-study.de.md#4-ursachenanalyse) |
| 5 | Contradictory persistent skills | [case-study.md](docs/case-study.md#5-contradictory-persistent-skills) | [case-study.de.md](docs/case-study.de.md#5-widersprüchliche-persistente-skills) |
| 6 | Derived governance rules | [case-study.md](docs/case-study.md#6-derived-governance-rules) | [case-study.de.md](docs/case-study.de.md#6-abgeleitete-governance-regeln) |
| 7 | Technical countermeasures | [case-study.md](docs/case-study.md#7-technical-countermeasures) | [case-study.de.md](docs/case-study.de.md#7-technische-gegenmaßnahmen) |
| 8 | Regression tests and remaining limits | [case-study.md](docs/case-study.md#8-regression-tests-and-remaining-limits) | [case-study.de.md](docs/case-study.de.md#8-regressionstests-und-verbleibende-grenzen) |

Full documents: **[English](docs/case-study.md)** - [Deutsch](docs/case-study.de.md)

Companion page: **[The hardening changes](docs/hardening-changes.md)** - each change made in
response to the incident, what it prevents, and why it works (plus what is still open).

## Architecture at a glance

![Architecture](docs/diagrams/architecture.svg)

The fleet is a set of long-running autonomous agent profiles (an orchestrator, several
specialists, a non-interactive dispatcher, background kanban workers and no-agent cron jobs)
sharing one machine, one shared long-term memory wiki and one set of persistent skills. The
design places a **single authorization decision point** - a fail-closed gate - in front of every
consequential action: publish, deploy, send, spend, dispatch, and any change to the agents' own
permissions or governance rules. Section 3 shows the path where it was not yet in front of one.

By design, the fleet was started **maximally open** and then restricted step by step - the
restriction itself was the experiment. (This is the operator's stated premise, not something the
artifacts alone prove - see
[section 1a](docs/case-study.md#1a-a-deliberate-starting-point-maximal-capability-then-progressive-restriction).)

![The consent timeline](docs/diagrams/consent-timeline.svg)

## The failure, and the fix, in code

`examples/gate.py` is a dependency-free model of both defaults. It has two evaluators:

- `evaluate_naive(...)` - the buggy default: **no answer is treated as consent.**
- `evaluate_fail_closed(...)` - the corrected default: **only an explicit, in-scope
  approval authorizes an action.**

Run the demonstration and the regression suite:

```bash
python examples/demo.py                      # prints a decision table
python -m unittest discover -s examples -v   # the regression tests
```

The regression tests encode the whole point of this case study as executable assertions
(summarised here; the actual suite is `examples/test_gate.py`):

```text
unanswered approval request  -> NOT authorized
relayed/acknowledged request -> NOT authorized
signal unreadable (error)    -> NOT authorized
first run (no prior state)   -> NOT authorized
explicit in-scope approval   -> authorized
approval out of scope        -> NOT authorized
```

If any *not-authorized* case ever returns *authorized*, the suite fails - that is the
regression guard against silence becoming consent.

## Repository layout

```text
.
├── README.md / README.de.md        # this file (EN first)
├── DISCLAIMER.md                   # what this is and is not
├── SECURITY.md                     # redaction rules for the public snapshot
├── CHANGELOG.md
├── LICENSE                         # MIT
├── .pre-commit-config.yaml         # local pre-commit checks
├── docs/
│   ├── case-study.md / .de.md      # the eight-part case study
│   ├── hardening-changes.md / .de.md  # companion page: the hardening changes
│   ├── diagrams/*.svg              # self-contained diagrams
│   └── test-evidence/
│       └── conformance-selftest.txt  # captured self-test output
├── examples/
│   ├── gate.py                     # fail-closed vs. fail-open, modeled
│   ├── demo.py                     # human-readable decision table
│   └── test_gate.py                # the regression tests
└── .github/
    ├── validate.py                 # repo self-check (links, anchors, SVG, JSON)
    └── workflows/
        └── silence-becomes-consent-docs.yml  # docs CI
```

## Honest limits

This case study does **not** claim the fleet is safe by construction. It documents a hardening
approach for one failure class - argued from the design and the illustrative tests here, not measured
in production - and states its residue:

- A gate is only as strong as its **state discipline**: an at-least-once crash between a side
  effect and the state write can re-trigger the action (a duplicate).
- **Persistent skills drift.** When a per-profile copy shadows a canonical source, an outdated
  and more permissive instruction can keep governing an agent long after it was corrected.
- Some controls depend on **human availability**: a break-glass override is intentionally
  human-gated, which is a strength (accountability) and a limit (latency).
- Parts of the underlying canonical text may be **unreachable under an egress lockdown**, so an
  automated watcher can only verify what it can actually fetch.

Each of these is described and evidenced in
[section 8](docs/case-study.md#8-regression-tests-and-remaining-limits).

## License

MIT - see [LICENSE](LICENSE). Diagrams and text are original; no third-party assets.
