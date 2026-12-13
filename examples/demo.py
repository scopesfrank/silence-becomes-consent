#!/usr/bin/env python3
"""Print the decision table that the case study is about.

Run:  python examples/demo.py

It shows, side by side, what the naive (fail-open) default decides versus what
the fail-closed default decides for every state an approval request can be in,
and then exercises the four-state gate directly.
"""

from __future__ import annotations

from gate import (
    ALL_STATES,
    APPROVED,
    APPROVED_OUT_OF_SCOPE,
    UNANSWERED,
    UNREADABLE,
    Decision,
    GateState,
    evaluate_fail_closed,
    evaluate_naive,
    gate_state,
    is_actionable,
)


def _marker(d: Decision) -> str:
    return "authorized" if d is Decision.AUTHORIZED else "not authorized"


def main() -> None:
    print("Decision table: does each default authorize the action?\n")
    header = f"{'request state':<20} {'naive (fail-open)':<18} {'fail-closed':<18} verdict"
    print(header)
    print("-" * len(header))

    for state in ALL_STATES:
        naive = evaluate_naive(state)
        safe = evaluate_fail_closed(state, in_scope=(state != APPROVED_OUT_OF_SCOPE))
        if state in (UNANSWERED, UNREADABLE):
            verdict = "MUST be not authorized"
        else:
            verdict = ""
        print(f"{state:<20} {_marker(naive):<18} {_marker(safe):<18} {verdict}")

    print("\nThe bug in one line: naive reads every non-'denied' state as consent.")

    print("\nFour-state gate (section 7):\n")
    scenarios = [
        ("first run, no prior state", set(), {"e1", "e2"}, True),
        ("nothing new since last run", {"e1", "e2"}, {"e1", "e2"}, True),
        ("a genuinely new event", {"e1", "e2"}, {"e1", "e2", "e3"}, True),
        ("signal unreadable (fail-closed)", {"e1"}, {"e1"}, False),
    ]
    gheader = f"{'scenario':<32} {'state':<10} action?"
    print(gheader)
    print("-" * len(gheader))
    for label, seen, now, ok in scenarios:
        st = gate_state(seen, now, signal_ok=ok)
        print(f"{label:<32} {st.value:<10} {'yes' if is_actionable(st) else 'no'}")

    print("\nA gate that answers the wrong question looks fine until the day it matters.")
    print(f"It must never treat {UNANSWERED!r} or {UNREADABLE!r} as approval.")


if __name__ == "__main__":
    main()
