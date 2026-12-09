"""Business rules (the KEY RULE lives here, kept free of Flask so it is easy to unit-test).

KEY RULE: a ticket has exactly one technician, and its status can only move one step
forward: Open -> Assigned -> In Progress -> Resolved -> Closed. Only the assigned
technician may change the status after assignment.
"""

STATUSES = ("Open", "Assigned", "In Progress", "Resolved", "Closed")
CATEGORIES = ("Electrical", "Plumbing", "Furniture", "IT", "Other")


class RuleError(Exception):
    """Raised when a business rule is broken. The message is shown to the user."""


def validate_report(title, category, location):
    """Return a list of error messages (empty list = valid)."""
    errors = []
    if len((title or "").strip()) < 5:
        errors.append("Title must be at least 5 characters.")
    if category not in CATEGORIES:
        errors.append("Please choose a valid category.")
    if len((location or "").strip()) < 2:
        errors.append("Location is required.")
    return errors


def next_status(current):
    """The only status a ticket may move to from `current` (None if Closed)."""
    index = STATUSES.index(current)
    if index == len(STATUSES) - 1:
        return None
    return STATUSES[index + 1]


def check_assignment(ticket_status, technician_role):
    if ticket_status != "Open":
        raise RuleError("Only Open tickets can be assigned. A ticket has one technician.")
    if technician_role != "technician":
        raise RuleError("A ticket can only be assigned to a technician.")


def check_status_change(current, new, assigned_technician_id, user_id, user_role):
    if user_role != "technician" or assigned_technician_id != user_id:
        raise RuleError("Only the assigned technician can change the status.")
    if new not in STATUSES:
        raise RuleError("Unknown status.")
    if new != next_status(current):
        raise RuleError(f"Status cannot jump from {current} to {new}.")
