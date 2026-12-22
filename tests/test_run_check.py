from datetime import datetime, timedelta

from escalation import Issue, NotificationError, run_check

NOW = datetime(2026, 12, 21, 10, 0)


class FakeNotifier:
    """Stands in for the real notification channel; fails the first `fail_times` calls."""

    def __init__(self, fail_times=0):
        self.fail_times = fail_times
        self.sent = []

    def send(self, escalation):
        if self.fail_times > 0:
            self.fail_times -= 1
            raise NotificationError("channel is down")
        self.sent.append(escalation)


def hazard_issue(minutes):
    return Issue(id=1, hazard=True, status="New", created_at=NOW - timedelta(minutes=minutes))


# ---- Cycle 5: a failed notification is not recorded and is retried at the next check ----
def test_failed_notification_is_retried_at_the_next_check():
    done = set()
    notifier = FakeNotifier(fail_times=1)

    first = run_check([hazard_issue(30)], NOW, done, notifier)
    assert first.sent == []
    assert len(first.failed) == 1
    assert done == set()

    second = run_check([hazard_issue(31)], NOW + timedelta(minutes=1), done, notifier)
    assert len(second.sent) == 1
    assert second.failed == []
    assert done == {(1, 1)}


def test_successful_notification_is_sent_only_once():
    done = set()
    notifier = FakeNotifier()

    run_check([hazard_issue(30)], NOW, done, notifier)
    run_check([hazard_issue(31)], NOW + timedelta(minutes=1), done, notifier)

    assert len(notifier.sent) == 1
