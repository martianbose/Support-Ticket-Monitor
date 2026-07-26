"""SLA and queue-priority calculations."""

from datetime import datetime, timedelta, timezone

from .models import Ticket, TicketAssessment

SLA_HOURS = {"critical": 4, "high": 8, "medium": 24, "low": 48}


def assess_ticket(ticket: Ticket, now: datetime | None = None) -> TicketAssessment:
    current = now or datetime.now(timezone.utc)
    due = ticket.created_at + timedelta(hours=SLA_HOURS[ticket.priority])
    remaining = round((due - current).total_seconds() / 3600, 1)
    if ticket.status in {"resolved", "closed"}:
        comparison = ticket.resolved_at or ticket.updated_at
        sla_status = "met" if comparison <= due else "breached"
    elif remaining < 0:
        sla_status = "breached"
    elif remaining <= 2:
        sla_status = "at-risk"
    else:
        sla_status = "on-track"
    return TicketAssessment(ticket, due, sla_status, remaining)


def queue_rank(assessment: TicketAssessment) -> tuple[int, float]:
    order = {"breached": 0, "at-risk": 1, "on-track": 2, "met": 3}
    return order[assessment.sla_status], assessment.hours_remaining
