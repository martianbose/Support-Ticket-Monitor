# Architecture

The responsive browser dashboard calls a FastAPI REST service. The API validates
customer requests and workflow changes, applies priority-specific SLA rules,
and stores the support queue in SQLite.

```text
Support dashboard
       |
       v
FastAPI endpoints and validation
       |
       v
SLA assessment and queue ranking
       |
       v
SQLite ticket repository
```

SLA windows are four hours for critical tickets, eight for high, 24 for medium,
and 48 for low priority. Render deploys the same application through the
included Blueprint.
