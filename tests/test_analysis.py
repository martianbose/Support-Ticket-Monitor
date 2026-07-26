from datetime import datetime, timedelta, timezone

from support_monitor.analysis import assess_ticket
from support_monitor.models import Ticket


def ticket(created_at, priority="high", status="open", resolved_at=None):
    return Ticket("T-1", "Customer", "c@example.com", "Help needed", "Technical", priority, status, "Agent", created_at, resolved_at or created_at, resolved_at)


def test_open_ticket_breaches_sla():
    now = datetime.now(timezone.utc)
    result = assess_ticket(ticket(now - timedelta(hours=9)), now)
    assert result.sla_status == "breached"
    assert result.hours_remaining == -1


def test_resolved_ticket_meets_sla():
    now = datetime.now(timezone.utc)
    created = now - timedelta(hours=5)
    result = assess_ticket(ticket(created, status="resolved", resolved_at=created + timedelta(hours=3)), now)
    assert result.sla_status == "met"
