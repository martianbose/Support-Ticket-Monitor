# Support Ticket Monitor

A portfolio-ready customer-support operations system that prioritizes incoming
requests, monitors service levels, and tracks tickets through resolution.

## Features

- Create and manage customer-support tickets
- Track priority, status, category, assignee, and customer details
- Calculate SLA deadlines for every ticket
- Detect at-risk and breached service commitments
- Rank the live support queue by urgency
- Show workload by team member
- Measure open, resolved, and unassigned tickets
- Export ticket history as CSV
- Responsive dashboard and documented REST API

## Run locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[test]"
support-monitor serve
```

Open the dashboard at http://127.0.0.1:8000 and the API documentation at
http://127.0.0.1:8000/docs. Seven realistic demonstration tickets are created
automatically on the first start.

## Test

```bash
pytest
```

## API

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/tickets` | Prioritized support queue |
| `POST` | `/tickets` | Create a customer request |
| `PATCH` | `/tickets/{ticket_id}` | Assign or update a ticket |
| `GET` | `/summary` | Support and SLA metrics |
| `GET` | `/tickets/export.csv` | Export the ticket ledger |
| `GET` | `/health` | Service health check |

## Deployment

The included `render.yaml` creates a public Render web service. Its free
portfolio configuration uses temporary SQLite storage. A production version
should use PostgreSQL, authentication, role-based permissions, notifications,
and durable backups.
