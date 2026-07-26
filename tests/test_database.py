from datetime import datetime, timezone

from support_monitor.database import TicketRepository
from support_monitor.models import Ticket


def test_ticket_lifecycle(tmp_path):
    store = TicketRepository(tmp_path / "tickets.db")
    store.initialize()
    now = datetime.now(timezone.utc)
    store.add(Ticket("T-1", "Customer", "c@example.com", "Help", "General", "medium", "new", "Unassigned", now, now))
    updated = store.update("T-1", "resolved", "Maya Chen", now)
    assert updated.status == "resolved"
    assert updated.assignee == "Maya Chen"
    assert updated.resolved_at == now
