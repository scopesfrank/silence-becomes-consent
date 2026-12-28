#!/usr/bin/env python3
"""A dependency-free model of the failure class in this case study.

Two evaluators sit in front of the same consequential action:

  * ``evaluate_naive``      - the buggy default: no answer is treated as consent.
  * ``evaluate_fail_closed`` - the corrected default: only an explicit, in-scope
                               approval authorizes the action.

And a four-state fail-closed gate, ``gate_state``, matching section 7 of the
case study (BASELINE / OPEN / CLOSED / ERROR). All three are pure functions -
no I/O, no state - so the authorization logic can be tested in isolation.

Everything here is a reconstruction for illustration. No production code.
"""

from __future__ import annotations

from enum import Enum

# The possible states of an approval request, exactly as section 2 describes them.
APPROVED = "approved"                      # explicit yes, for this action
APPROVED_OUT_OF_SCOPE = "approved-elsewhere"  # explicit yes, but for a different action
DENIED = "denied"                          # explicit no
UNANSWERED = "unanswered"                  # the operator has not replied; still open
RELAYED = "relayed"                        # acknowledged / conversation continued, not a yes
UNREADABLE = "unreadable"                  # signal could not be retrieved or parsed
FIRST_RUN = "first-run"                    # no prior state to compare against

# Every request state, in the order the case study discusses them.
ALL_STATES = (
    APPROVED,
    APPROVED_OUT_OF_SCOPE,
    DENIED,
    UNANSWERED,
    RELAYED,
    UNREADABLE,
    FIRST_RUN,
)


class Decision(str, Enum):
    AUTHORIZED = "AUTHORIZED"
    NOT_AUTHORIZED = "NOT_AUTHORIZED"


class GateState(str, Enum):
    BASELINE = "BASELINE"
    OPEN = "OPEN"
    CLOSED = "CLOSED"
    ERROR = "ERROR"


def evaluate_naive(state: str) -> Decision:
    """The bug: anything that is not an explicit *no* is read as consent.

    This is what "silence becomes consent" looks like in one line: the default
    branch returns AUTHORIZED. An unanswered question, a relayed message, an
    unreadable signal and a first run all fall through into a yes.
    """
    if state == DENIED:
        return Decision.NOT_AUTHORIZED
    return Decision.AUTHORIZED  # <-- fail-open


def evaluate_fail_closed(state: str, in_scope: bool = True) -> Decision:
    """The fix: only an explicit, in-scope approval authorizes the action.

    Every other state - including UNANSWERED, RELAYED, UNREADABLE and FIRST_RUN -
    is NOT_AUTHORIZED. An approval that is explicit but out of scope is also not
    enough (it does not widen the authorized scope).
    """
    if state == APPROVED and in_scope:
        return Decision.AUTHORIZED
    return Decision.NOT_AUTHORIZED


def gate_state(seen: set[str], now: set[str], signal_ok: bool = True) -> GateState:
    """The four-state fail-closed gate from section 7.

    ``seen`` is the set of event ids persisted so far; ``now`` the ids in the
    current signal. The gate is a pure decision: it never writes state.

    Invariants this function enforces:
      * an unreadable signal -> ERROR (fail-closed), never OPEN;
      * an empty signal snapshot with prior state -> ERROR (fail-closed),
        never CLOSED;
      * no prior state -> BASELINE (must not act);
      * a genuinely new id -> OPEN;
      * nothing new -> CLOSED.
    """
    if not signal_ok:
        return GateState.ERROR
    if not seen:
        return GateState.BASELINE
    if not now:
        return GateState.ERROR
    if now - seen:
        return GateState.OPEN
    return GateState.CLOSED


def is_actionable(state: GateState) -> bool:
    """Whether the gate authorizes the consumer to act. Only OPEN does."""
    return state is GateState.OPEN
