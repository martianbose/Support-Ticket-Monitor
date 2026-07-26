"""FastAPI service for support operations."""

import os
import sqlite3
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .analysis import assess_ticket, queue_rank
from .database import TicketRepository
from .demo import seed_demo
from .models import Ticket


class TicketInput(BaseModel):
    customer: str = Field(min_length=1, max_length=100)
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$", max_length=150)
    subject: str = Field(min_length=3, max_length=200)
    category: str = Field(min_length=1, max_length=60)
    priority: str = Field(pattern="^(critical|high|medium|low)$")
    assignee: str = Field(default="Unassigned", min_length=1, max_length=100)


class TicketUpdate(BaseModel):
    status: str = Field(pattern="^(new|open|pending|resolved|closed)$")
    assignee: str = Field(min_length=1, max_length=100)


def repository() -> TicketRepository:
    store = TicketRepository(Path(os.environ.get("SUPPORT_TICKET_DB", "support_tickets.db")))
    store.initialize()
    return store


def payload(ticket: Ticket) -> dict[str, object]:
    assessment = assess_ticket(ticket)
    return {
        "ticket_id": ticket.ticket_id, "customer": ticket.customer, "email": ticket.email,
        "subject": ticket.subject, "category": ticket.category, "priority": ticket.priority,
        "status": ticket.status, "assignee": ticket.assignee,
        "created_at": ticket.created_at, "updated_at": ticket.updated_at,
        "resolved_at": ticket.resolved_at, "sla_due_at": assessment.sla_due_at,
        "sla_status": assessment.sla_status, "hours_remaining": assessment.hours_remaining,
    }


@asynccontextmanager
async def lifespan(_: FastAPI):
    store = repository()
    seed_demo(store)
    yield


app = FastAPI(
    title="Support Ticket Monitor API",
    version="0.1.0",
    description="Prioritize customer requests, monitor SLAs, and manage resolution workflows.",
    lifespan=lifespan,
)
web = Path(__file__).with_name("web")
app.mount("/assets", StaticFiles(directory=web), name="assets")


@app.get("/", response_class=FileResponse)
def dashboard() -> FileResponse:
    return FileResponse(web / "index.html")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/tickets")
def tickets(
    status: str | None = None,
    limit: int = Query(default=100, ge=1, le=500),
    store: TicketRepository = Depends(repository),
) -> dict[str, object]:
    items = store.list()
    if status:
        items = [item for item in items if item.status == status]
    assessed = sorted((assess_ticket(item) for item in items), key=queue_rank)
    return {"tickets": [payload(item.ticket) for item in assessed[:limit]]}


@app.get("/summary")
def summary(store: TicketRepository = Depends(repository)) -> dict[str, object]:
    items = store.list()
    assessed = [assess_ticket(item) for item in items]
    open_items = [item for item in assessed if item.ticket.status not in {"resolved", "closed"}]
    resolved = [item for item in assessed if item.ticket.status in {"resolved", "closed"}]
    response_hours = [
        (item.ticket.resolved_at - item.ticket.created_at).total_seconds() / 3600
        for item in resolved if item.ticket.resolved_at
    ]
    return {
        "total_tickets": len(items),
        "open_tickets": len(open_items),
        "unassigned_tickets": sum(item.ticket.assignee == "Unassigned" for item in open_items),
        "sla_at_risk": sum(item.sla_status == "at-risk" for item in open_items),
        "sla_breached": sum(item.sla_status == "breached" for item in open_items),
        "resolved_tickets": len(resolved),
        "average_resolution_hours": round(sum(response_hours) / len(response_hours), 1) if response_hours else 0,
    }


@app.post("/tickets", status_code=201)
def create_ticket(data: TicketInput, store: TicketRepository = Depends(repository)) -> dict[str, object]:
    now = datetime.now(timezone.utc)
    ticket = Ticket(
        ticket_id=f"TKT-{uuid4().hex[:6].upper()}", created_at=now, updated_at=now,
        status="new", resolved_at=None, **data.model_dump(),
    )
    try:
        store.add(ticket)
    except sqlite3.IntegrityError as error:
        raise HTTPException(status_code=409, detail="Ticket identifier conflict.") from error
    return payload(ticket)


@app.patch("/tickets/{ticket_id}")
def update_ticket(
    ticket_id: str, data: TicketUpdate, store: TicketRepository = Depends(repository),
) -> dict[str, object]:
    try:
        ticket = store.update(ticket_id, data.status, data.assignee, datetime.now(timezone.utc))
    except KeyError as error:
        raise HTTPException(status_code=404, detail="Ticket not found.") from error
    return payload(ticket)


@app.get("/tickets/export.csv")
def export_tickets(store: TicketRepository = Depends(repository)) -> Response:
    rows = ["ticket_id,customer,subject,category,priority,status,assignee,sla_status,created_at"]
    for ticket in store.list():
        item = payload(ticket)
        values = [item[key] for key in ("ticket_id", "customer", "subject", "category", "priority", "status", "assignee", "sla_status", "created_at")]
        rows.append(",".join(f'"{value}"' if "," in str(value) else str(value) for value in values))
    return Response("\n".join(rows), media_type="text/csv", headers={"Content-Disposition": "attachment; filename=support-tickets.csv"})
