import pytest

import rules


@pytest.mark.parametrize("current,expected", [
    ("Open", "Assigned"),
    ("Assigned", "In Progress"),
    ("In Progress", "Resolved"),
    ("Resolved", "Closed"),
    ("Closed", None),
])
def test_next_status_moves_one_step(current, expected):
    assert rules.next_status(current) == expected


def test_valid_report_has_no_errors():
    assert rules.validate_report("Broken light", "Electrical", "Hall B") == []


def test_invalid_report_collects_all_errors():
    errors = rules.validate_report("Hi", "Magic", "")
    assert len(errors) == 3


def test_assignment_only_for_open_tickets():
    with pytest.raises(rules.RuleError):
        rules.check_assignment("Assigned", "technician")


def test_assignment_only_to_technicians():
    with pytest.raises(rules.RuleError):
        rules.check_assignment("Open", "reporter")


def test_assignment_of_open_ticket_to_technician_is_allowed():
    rules.check_assignment("Open", "technician")


def test_status_cannot_skip_steps():
    with pytest.raises(rules.RuleError, match="cannot jump"):
        rules.check_status_change("Assigned", "Resolved", 3, 3, "technician")


def test_status_cannot_go_backwards():
    with pytest.raises(rules.RuleError):
        rules.check_status_change("Resolved", "In Progress", 3, 3, "technician")


def test_only_assigned_technician_can_change_status():
    with pytest.raises(rules.RuleError, match="assigned technician"):
        rules.check_status_change("Assigned", "In Progress", 3, 4, "technician")


def test_non_technician_cannot_change_status():
    with pytest.raises(rules.RuleError):
        rules.check_status_change("Assigned", "In Progress", 3, 3, "admin")


def test_unknown_status_is_rejected():
    with pytest.raises(rules.RuleError, match="Unknown"):
        rules.check_status_change("Assigned", "Flying", 3, 3, "technician")


def test_valid_status_change_is_allowed():
    rules.check_status_change("Assigned", "In Progress", 3, 3, "technician")
