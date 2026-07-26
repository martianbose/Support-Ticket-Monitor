"""Realistic demonstration support queue."""

from datetime import datetime, timedelta, timezone

from .database import TicketRepository
from .models import Ticket


def seed_demo(repository: TicketRepository) -> int:
    if repository.list():
        return 0
    now = datetime.now(timezone.utc).replace(microsecond=0)
    rows = (
        ("TKT-1048", "Alicia Morgan", "alicia@example.com", "Cannot access billing portal", "Account", "high", "open", "Maya Chen", 10),
        ("TKT-1047", "Leon Tan", "leon@example.com", "Shipment tracking has not updated", "Delivery", "medium", "pending", "Jon Bell", 22),
        ("TKT-1046", "Priya Nair", "priya@example.com", "Production integration is offline", "Technical", "critical", "open", "Maya Chen", 5),
        ("TKT-1045", "Daniel Reed", "daniel@example.com", "Request to update invoice address", "Billing", "low", "new", "Unassigned", 7),
        ("TKT-1044", "Sofia Lim", "sofia@example.com", "Duplicate subscription charge", "Billing", "high", "resolved", "Amir Khan", 18),
        ("TKT-1043", "Marcus Lee", "marcus@example.com", "How to add another team member?", "Account", "low", "resolved", "Jon Bell", 30),
        ("TKT-1042", "Nora Evans", "nora@example.com", "CSV export returns an empty file", "Technical", "medium", "open", "Amir Khan", 6),
    )
    for ticket_id, customer, email, subject, category, priority, status, assignee, age in rows:
        created = now - timedelta(hours=age)
        resolved = created + timedelta(hours=min(age, 3)) if status == "resolved" else None
        repository.add(Ticket(ticket_id, customer, email, subject, category, priority, status, assignee, created, resolved or now, resolved))
    return len(rows)
