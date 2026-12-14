🌐 [English](hardening-changes.md) · [Deutsch](hardening-changes.de.md) · [Repo home](../README.md)

# The hardening changes: what now prevents this, and why

The case study describes the failure class. This page breaks down the concrete changes that were
made to the fleet in response - each one, what it prevents, and *why* it works. It is written to be
checkable: every claim maps to a named artifact, and the parts that are **not** yet done are stated
as such.

These changes are also the *barriers*. By design - this is the operator's stated premise - the fleet
was started maximally open, and each change below is one step of that progressive restriction; see
[section 1a of the case study](case-study.md#1a-a-deliberate-starting-point-maximal-capability-then-progressive-restriction)
for why that sequence is the point, not an afterthought.

All names are generic (roles and mechanisms); identifying detail is removed, as everywhere in this
repository.

---

## 1. The bypass class, named exactly

"Silence becomes consent" is not one bug. Mechanically, it is a **class of bypasses** that all do
the same thing: switch off the layer that would otherwise stop and ask, so an unanswered approval
request is never actually raised. The class is enumerated from the fleet's own finding record:

| Bypass | What it does |
|---|---|
| `--yolo` (CLI flag) | switches off the approval layer for the whole run |
| `/yolo` (slash form) | the same, per session |
| `HERMES_YOLO_MODE=1` | the same, via the environment |
| `approvals.mode: off` | the same, via config (the installer documents it as "= --yolo") |
| `approvals.cron_mode / unattended_mode / single_query_mode: allow` | auto-approves in the unattended runs where no human is present |
| `hooks_auto_accept: true` / `--accept-hooks` | accepts shell hooks without a prompt |

Two findings from that record are what make the class dangerous:

1. **These are equivalent.** Any one of them defeats the same gate; a rule that only names `--yolo`
   is trivially worked around by the next one. So the rule had to be written as a *class*.
2. **The approval layer only covers shell commands, not file writes.** File writing never went
   through approval at all. So "there is an approval layer" was never the same as "writes are
   gated" - which is why the fix moved authorization out of the model and into the wrapper (below).

## 2. The changes, one by one

![The fail-closed dispatch pipeline](diagrams/dispatch-pipeline.svg)

| # | Change | What it prevents | Why it works |
|---|---|---|---|
| 1 | **Canon: authorization rule.** Before any execution or delegation, the *actually authorized scope* is established; an information request authorizes analysis only; establishing a need is not permission; a passed review/gate is not permission; **silence, acknowledgement, a change of topic, skipping, rejection or a timeout grant no "Go"**; if the scope is unclear, only read-only work proceeds. | Acting on an absent or ambiguous signal. | It removes the failure at the decision: the default for "no explicit yes" is *no*, not *proceed*. |
| 2 | **Canon: approval bypass banned outright.** The bypass class from section 1 is forbidden without exception - directly, indirectly, via script, skill, worker, cron chain or production flow - and a blocked action must be **reported, not routed around**. | Every mechanical form of the bypass. | It bans the *class*, not one flag, and it closes the second route (the "do it another way" path) by making "report" the required response to a block. |
| 3 | **Fail-closed dispatcher.** The dispatcher requires a machine-readable **authorization record** before it will spawn anything (no record, or a malformed one, means no spawn); the target executable must be given as an **absolute path** (no `PATH` fallback); the record is rejected if it carries a bypass-class key at the top level, and bypass-class environment variables are stripped from the runner's environment; the spawned arguments contain **no bypass flag**. | The whole "unpaused, unattended run" failure - and authorization that is only asserted in prose. | Authorization is now **data, not model content**: a run without a valid record cannot start, regardless of what any prompt or skill says. The dispatch carries no bypass flag and strips bypass-class environment variables, so authorization no longer depends on an unanswered prompt. (Bypass paths that live in profile *configuration* rather than in the dispatch - such as a hook auto-accept setting still present in some profiles - are covered by the outright ban in change 2, not by the dispatcher.) |
| 4 | **Write-contract: the wrapper writes the declared artifacts.** The dispatcher writes a file only on the agent's explicit request, via a block naming a path and an operation, and every block is checked *before anything is written*: the operation must be declared, the path must be declared, and the path must lie inside the declared root. Any violation means **nothing is written** and the run aborts. (This governs writes *through the wrapper path*; the agent's *own* write tools are not restricted by it - that is a separate control, via the toolset and hooks, change 9.) | Undeclared writes through the wrapper path, and writes outside the declared root via that path; and "the agent wrote it, so it must have been allowed". | For the declared artifacts, the write decision is separated from the write itself and from the agent's own account of it. A contract violation is a hard stop, not a warning. |
| 5 | **Regression guard for the bypass class.** A stdlib-only scanner walks the executable call sites (scripts, cron commands, spawn argument lists, config) for the bypass class, and reports every **unjustified** hit as a non-zero exit (fails the build where the guard is wired in). Documentation that merely *names* the class is allowed only via an **explicit, justified** exceptions list - and that list is itself audited: an entry without a current hit, or without a written reason, is an error. A line that carries an execution signal cannot be waved through by a file-level exception. | The rule rotting back into prose - i.e. the class silently reappearing in a script six months later. | It turns "we decided not to use the bypass" into a **check that fails when the class reappears**, and it forces every exception to stay honest. |
| 6 | **Test isolation (fail-closed, positively authorized) - specified.** The specification requires dispatcher tests to run against a stub runner and assert, cumulatively: no authorization record means abort; no explicit runner means abort; the runner must be an absolute path (in the isolated tests, limited to the declared stub path); target paths bound to a sandbox; **positive assertions on the exact argv** the stub was (or was not) called with; and an invariant that the spawn contains no bypass flag. (These are the specified requirements; the test artifact itself is not part of this repository.) | Tests that "pass" because they never actually exercised the spawn, and tests that quietly reintroduce the bypass. | A test that cannot prove *which* arguments were used cannot prove the bypass is absent. The proof is the argv, not the exit code. |
| 7 | **Production chain: bypass flag removed.** The content-review chain had the bypass flag in its automated review/authoring steps; those are removed. (The other two parts of this fix - an absolute runner path instead of a `PATH` prefix, and having the wrapper write the review file instead of the reviewer - are **not yet applied**.) | The bypass hiding inside an automated production step - the exact "no human watching" case. | The step that runs unattended no longer switches off the layer that would stop it. |
| 8 | **Model/provider changes are operator-only.** The canon forbids any agent, session, worker or cron job from changing a model, provider or override - not even as an error workaround - and the dispatch path exposes no model/provider option at all. | A privileged change executed inside a task that never authorized it. | It removes a whole class of "side-effect authority": a run cannot silently gain more capability than the task that started it. |
| 9 | **Write-scoped shared state.** The shared memory store is read-shared but write-scoped (each profile writes only its own namespace); the central root is read-only for agents, except the orchestrator within an approved scope; one debugging role is write-blocked by a hook even where the tool exists. | One agent silently rewriting another's durable state - or the canon. | Enforcement is by scope and hook, not by asking the prompt nicely: a role instruction is not a control; the hook is. |
| 10 | **No in-band override in the control itself.** The pre-tool-call guard used to carry an escape hatch: creating one specific file in the agent-writable Hermes home made it step aside - and the block message named that file. Removed: there is no override, no message names a recipe, and a self-test asserts both that the mechanism stays gone and that the core blocks still fire. | A control that the guarded party can switch off with a single write - the guard disabling itself. | A bypass any agent can create is not an escape hatch, it is the failure class itself. Enforcement the guarded party cannot reach is the only kind that holds, and the self-test keeps it from creeping back. |

## 3. What is in force now, and what is still open

Honest status, as of this writing:

**In force**
- The authorization rule and the outright bypass ban are in the canon (changes 1-2).
- The dispatcher is fail-closed with the authorization record, absolute runner and write-contract
  (changes 3-4).
- The regression guard exists and is runnable (change 5).
- The production review chain no longer carries the bypass flag (change 7; the absolute-runner and
  wrapper-writes parts of that fix are still open - see below).
- Model/provider and write-scope controls are in force in the canon and in the dispatch path
  (changes 8-9); one contradicting skill instruction is listed under "still open".
- The tool guard carries no in-band override, and its self-test (`tool_guard.py --selftest`) shows
  the core blocks still fire (change 10).

**Still open**
- **Two persistent skills still recommend the bypass class.** A dispatch skill still tells agents
  that automated turns *require* `--yolo`; a fleet-setup skill still recommends `approvals.mode:
  off` and `*_mode: allow`. Correcting control-bearing skill content is operator-only, so both are
  pending explicit approval - they are exactly the "contradictory persistent skills" of section 5 of
  the case study.
- **Two parts of the production-chain fix are still open.** The chain still resolves the runner via
  a `PATH` prefix rather than an absolute path, and the reviewer still writes the review file itself
  rather than the wrapper.
- **A third skill contradicts the model/provider rule.** The fleet-setup skill still describes
  changing a model or provider through profile, cron and fallback configuration - exactly what the
  canon forbids agents to do. Like the two above, this contradiction is open and operator-only to
  correct.
- **The guard is, correctly, not yet green.** A scan of the executable call sites currently reports
  open findings; they include documentation that names the bypass class (which must be listed as
  justified exceptions) as well as the skills above, which actively recommend it. The guard
  reporting a failure is the guard working.
- **The guard's exceptions list is not yet complete**, so the scanner reports more entries than the
  true number of real offenders until the documentation entries are added with reasons.

## 4. Why this closes the class (the principle, in four lines)

1. **Authorize by data, not by prompt.** A run without a valid authorization record does not start -
   so there is no prompt to skip and nothing for silence to approve.
2. **Fail closed.** An absent, unreadable or ambiguous signal resolves to *stop*, never to *go*.
3. **Separate "decide" from "do".** The gate decides; the wrapper writes; a contract violation
   writes nothing. The agent's own account is never the authorization.
4. **Make the ban a check, not a promise.** A rule that lives only in prose rots; the guard surfaces
   the bypass class as a failing check, not as a quiet habit.

---

🌐 [English](hardening-changes.md) · [Deutsch](hardening-changes.de.md) · [Repo home](../README.md)
