# Security and redaction

This repository is a public snapshot. It was produced from a private system under one rule: **if a
detail can identify a person, a machine, a channel or a credential, it does not ship.**

## What is deliberately excluded

- **Identity:** no operator name, no personal data, no account identifiers.
- **Environment:** no absolute filesystem paths, hostnames, usernames, or machine identifiers.
- **Channels and sessions:** no chat, channel, board, or session identifiers.
- **Secrets:** no API keys, tokens, passwords, or any credential material - and none is needed to
  run the examples (they are pure standard-library Python).
- **Live data:** no runtime state, no event ids from the real system, no records.

Only role names (orchestrator, specialist, dispatcher, worker, cron job) are kept, because they
carry the reasoning and are not identifying.

## What is included, and why it is safe

- **Illustrative code** (`examples/`) that models the failure class with synthetic inputs. It has no
  external dependencies and makes no network calls.
- **Diagrams** that are hand-authored, self-contained SVGs (no external references, no remote fonts,
  no scripts).
- **Documentation** that describes mechanisms conceptually, without reconstructing any real
  configuration.

## Controls on this repository

- A **secret scan** (gitleaks) runs on every push; the pre-commit hook runs the same scan locally.
- A **self-check** validates every SVG as well-formed XML, every JSON as valid, and every local link
  as resolvable, so the docs cannot silently rot.
- The `.gitignore` blocks common sensitive binary types (`*.wav`, `*.glb`, `*.safetensors`, `*.mp4`,
  `*.db`) and local secret files.

## Reporting

If you believe something here still reveals identifying or sensitive information, please open an
issue (without pasting the detail) and it will be redacted.
