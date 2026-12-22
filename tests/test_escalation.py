from datetime import datetime, timedelta

from escalation import Issue, due_escalations

NOW = datetime(2026, 12, 21, 10, 0)


def make_issue(age, hazard=True, status="New", issue_id=1):
    """An issue that was created `age` before NOW."""
    return Issue(id=issue_id, hazard=hazard, status=status, created_at=NOW - age)


# ---- Cycle 1: a hazard issue that stays unassigned for 30 minutes is escalated ----
def test_hazard_issue_unassigned_for_30_minutes_escalates_to_level_1():
    result = due_escalations([make_issue(timedelta(minutes=30))], NOW, set())

    assert len(result) == 1
    assert result[0].issue_id == 1
    assert result[0].level == 1
    assert result[0].recipients == ("coordinator_on_duty", "campus_security")


# ---- Cycle 2: only open hazard issues that reached the threshold are escalated ----
def test_no_escalation_just_before_30_minutes():
    result = due_escalations([make_issue(timedelta(minutes=29, seconds=59))], NOW, set())

    assert result == []


def test_non_hazard_issue_is_never_escalated():
    result = due_escalations([make_issue(timedelta(minutes=45), hazard=False)], NOW, set())

    assert result == []


def test_assigned_hazard_issue_is_not_escalated():
    result = due_escalations([make_issue(timedelta(minutes=45), status="Assigned")], NOW, set())

    assert result == []


# ---- Cycle 3: at most one escalation record per level and issue ----
def test_level_1_is_not_repeated_when_it_was_already_done():
    result = due_escalations([make_issue(timedelta(minutes=45))], NOW, {(1, 1)})

    assert result == []


# ---- Cycle 4: level 2 after 60 minutes, and catching up after a stopped check ----
def test_level_2_goes_to_the_facilities_manager_after_60_minutes():
    result = due_escalations([make_issue(timedelta(minutes=60))], NOW, {(1, 1)})

    assert len(result) == 1
    assert result[0].level == 2
    assert result[0].recipients == ("facilities_manager",)


def test_no_level_2_just_before_60_minutes():
    result = due_escalations([make_issue(timedelta(minutes=59, seconds=59))], NOW, {(1, 1)})

    assert result == []


def test_both_levels_are_created_when_the_check_was_down_for_75_minutes():
    result = due_escalations([make_issue(timedelta(minutes=75))], NOW, set())

    assert [e.level for e in result] == [1, 2]
    
def test_level_2_is_not_repeated_when_already_done():
    result = due_escalations(
        [make_issue(timedelta(minutes=75))],
        NOW,
        {(1, 1), (1, 2)}
    )

    assert result == []


def test_negative_elapsed_time_does_not_escalate():
    result = due_escalations(
        [make_issue(timedelta(minutes=-5))],
        NOW,
        set()
    )

    assert result == []
