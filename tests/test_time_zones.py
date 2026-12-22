from datetime import datetime
from zoneinfo import ZoneInfo

from escalation import Issue, due_escalations

BERLIN = ZoneInfo("Europe/Berlin")


# ---- Cycle 6: elapsed time is real time, also across a daylight-saving change ----
def test_spring_forward_does_not_add_a_missing_hour():
    created = datetime(2026, 3, 29, 1, 30, tzinfo=BERLIN)   # CET, before the jump
    now = datetime(2026, 3, 29, 3, 5, tzinfo=BERLIN)        # CEST, 35 real minutes later
    issue = Issue(id=1, hazard=True, status="New", created_at=created)

    assert [e.level for e in due_escalations([issue], now, set())] == [1]  # not level 2


def test_fall_back_does_not_lose_the_repeated_hour():
    created = datetime(2026, 10, 25, 1, 50, tzinfo=BERLIN)           # CEST
    now = datetime(2026, 10, 25, 2, 35, tzinfo=BERLIN, fold=1)       # CET, 105 real minutes later
    issue = Issue(id=1, hazard=True, status="New", created_at=created)

    assert [e.level for e in due_escalations([issue], now, set())] == [1, 2]
