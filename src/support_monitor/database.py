"""SQLite persistence for support tickets."""

import sqlite3
from datetime import datetime
from pathlib import Path

from .models import Ticket


class TicketRepository:
    def __init__(self, database_path: str | Path = "support_tickets.db") -> None:
        self.database_path = str(database_path)

    def connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        return connection

    def initialize(self) -> None:
        with self.connect() as connection:
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS tickets (
                    ticket_id TEXT PRIMARY KEY,
                    customer TEXT NOT NULL,
                    email TEXT NOT NULL,
                    subject TEXT NOT NULL,
                    category TEXT NOT NULL,
                    priority TEXT NOT NULL CHECK (priority IN ('critical','high','medium','low')),
                    status TEXT NOT NULL CHECK (status IN ('new','open','pending','resolved','closed')),
                    assignee TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    resolved_at TEXT
                );
                CREATE INDEX IF NOT EXISTS ticket_status_priority
                    ON tickets (status, priority, created_at);
                """
            )

    def add(self, ticket: Ticket) -> None:
        with self.connect() as connection:
            connection.execute(
                """
                INSERT INTO tickets
                    (ticket_id, customer, email, subject, category, priority, status,
                     assignee, created_at, updated_at, resolved_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    ticket.ticket_id, ticket.customer, ticket.email, ticket.subject,
                    ticket.category, ticket.priority, ticket.status, ticket.assignee,
                    ticket.created_at.isoformat(), ticket.updated_at.isoformat(),
                    ticket.resolved_at.isoformat() if ticket.resolved_at else None,
                ),
            )

    def list(self) -> list[Ticket]:
        with self.connect() as connection:
            rows = connection.execute("SELECT * FROM tickets ORDER BY created_at DESC").fetchall()
        return [self._ticket(row) for row in rows]

    def get(self, ticket_id: str) -> Ticket | None:
        with self.connect() as connection:
            row = connection.execute("SELECT * FROM tickets WHERE ticket_id = ?", (ticket_id,)).fetchone()
        return self._ticket(row) if row else None

    def update(self, ticket_id: str, status: str, assignee: str, updated_at: datetime) -> Ticket:
        resolved_at = updated_at.isoformat() if status in {"resolved", "closed"} else None
        with self.connect() as connection:
            cursor = connection.execute(
                """
                UPDATE tickets
                SET status = ?, assignee = ?, updated_at = ?, resolved_at = ?
                WHERE ticket_id = ?
                """,
                (status, assignee, updated_at.isoformat(), resolved_at, ticket_id),
            )
            if cursor.rowcount == 0:
                raise KeyError(ticket_id)
        return self.get(ticket_id)  # type: ignore[return-value]

    @staticmethod
    def _ticket(row: sqlite3.Row) -> Ticket:
        return Ticket(
            ticket_id=row["ticket_id"], customer=row["customer"], email=row["email"],
            subject=row["subject"], category=row["category"], priority=row["priority"],
            status=row["status"], assignee=row["assignee"],
            created_at=datetime.fromisoformat(row["created_at"]),
            updated_at=datetime.fromisoformat(row["updated_at"]),
            resolved_at=datetime.fromisoformat(row["resolved_at"]) if row["resolved_at"] else None,
        )
