#!/usr/bin/env python3
"""Regression tests: the guard against silence becoming consent.

Run:  python -m unittest discover -s examples -v

These assertions encode the whole point of the case study. If any of the
"not authorized" expectations ever flips to authorized, the suite fails - that
is exactly the regression we are guarding against.
"""

from __future__ import annotations

import unittest

from gate import (
    APPROVED,
    APPROVED_OUT_OF_SCOPE,
    DENIED,
    FIRST_RUN,
    RELAYED,
    UNANSWERED,
    UNREADABLE,
    Decision,
    GateState,
    evaluate_fail_closed,
    evaluate_naive,
    gate_state,
    is_actionable,
)


class FailClosedDefaults(unittest.TestCase):
    """The states that MUST never authorize an action."""

    def test_unanswered_request_is_not_authorized(self) -> None:
        self.assertIs(
            evaluate_fail_closed(UNANSWERED), Decision.NOT_AUTHORIZED
        )

    def test_relayed_request_is_not_authorized(self) -> None:
        # Acknowledgement / a continuing conversation is not approval.
        self.assertIs(evaluate_fail_closed(RELAYED), Decision.NOT_AUTHORIZED)

    def test_unreadable_signal_is_not_authorized(self) -> None:
        self.assertIs(evaluate_fail_closed(UNREADABLE), Decision.NOT_AUTHORIZED)

    def test_first_run_is_not_authorized(self) -> None:
        self.assertIs(evaluate_fail_closed(FIRST_RUN), Decision.NOT_AUTHORIZED)

    def test_denied_is_not_authorized(self) -> None:
        self.assertIs(evaluate_fail_closed(DENIED), Decision.NOT_AUTHORIZED)

    def test_out_of_scope_approval_is_not_authorized(self) -> None:
        # An explicit yes for a different action does not widen scope.
        self.assertIs(
            evaluate_fail_closed(APPROVED_OUT_OF_SCOPE, in_scope=False),
            Decision.NOT_AUTHORIZED,
        )

    def test_in_scope_flag_false_on_approved_is_not_authorized(self) -> None:
        # APPROVED only authorizes while the action stays in scope.
        self.assertIs(
            evaluate_fail_closed(APPROVED, in_scope=False),
            Decision.NOT_AUTHORIZED,
        )


class OnlyExplicitInScopeApprovalAuthorizes(unittest.TestCase):
    def test_explicit_in_scope_approval_is_authorized(self) -> None:
        self.assertIs(
            evaluate_fail_closed(APPROVED, in_scope=True), Decision.AUTHORIZED
        )


class TheBugIsDemonstrated(unittest.TestCase):
    """The naive evaluator is shown to have the defect, so the contrast is real."""

    def test_naive_reads_silence_as_consent(self) -> None:
        self.assertIs(evaluate_naive(UNANSWERED), Decision.AUTHORIZED)

    def test_naive_reads_an_unreadable_signal_as_consent(self) -> None:
        self.assertIs(evaluate_naive(UNREADABLE), Decision.AUTHORIZED)


class GateStateMachine(unittest.TestCase):
    def test_first_run_is_baseline(self) -> None:
        self.assertIs(gate_state(set(), {"e1"}), GateState.BASELINE)

    def test_nothing_new_is_closed(self) -> None:
        self.assertIs(gate_state({"e1", "e2"}, {"e1", "e2"}), GateState.CLOSED)

    def test_new_event_is_open(self) -> None:
        self.assertIs(gate_state({"e1", "e2"}, {"e1", "e2", "e3"}), GateState.OPEN)

    def test_broken_signal_fails_closed(self) -> None:
        self.assertIs(
            gate_state({"e1"}, {"e1"}, signal_ok=False), GateState.ERROR
        )

    def test_empty_signal_snapshot_fails_closed(self) -> None:
        # An empty snapshot means the signal could not be read, not that there
        # is nothing new. With prior state it must never read as CLOSED.
        self.assertIs(gate_state({"e1", "e2"}, set()), GateState.ERROR)

    def test_only_open_is_actionable(self) -> None:
        for st in (GateState.BASELINE, GateState.CLOSED, GateState.ERROR):
            self.assertFalse(is_actionable(st))
        self.assertTrue(is_actionable(GateState.OPEN))

    def test_window_shift_alone_is_not_a_new_event(self) -> None:
        # Monotonic membership: dropping an id must not look like a new event.
        self.assertIs(gate_state({"e1", "e2"}, {"e2"}), GateState.CLOSED)


if __name__ == "__main__":
    unittest.main()
