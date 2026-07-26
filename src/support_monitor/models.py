"""Support-ticket domain models."""

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class Ticket:
    ticket_id: str
    customer: str
    email: str
    subject: str
    category: str
    priority: str
    status: str
    assignee: str
    created_at: datetime
    updated_at: datetime
    resolved_at: datetime | None = None


@dataclass(frozen=True, slots=True)
class TicketAssessment:
    ticket: Ticket
    sla_due_at: datetime
    sla_status: str
    hours_remaining: float
