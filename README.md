# ResolveIQ — Intelligent Complaint & Support Management

ResolveIQ is a portfolio-ready MVP that demonstrates complaint intake, rule-based triage, support-team routing, ticket lifecycle management, and operational analytics.

## Features
- Create and validate customer support tickets through a REST API.
- Automatically classify tickets into Billing, Technical, Delivery, Account, or General.
- Estimate sentiment and assign Low / Medium / High priority.
- Route tickets to a suggested support team.
- Track Open, In Progress, Resolved, and Closed states.
- View ticket queue and operational metrics in a Streamlit dashboard.
- Automated unit and API lifecycle tests.

> **Honest implementation note:** the initial triage engine is explainable keyword/rule-based logic, not a trained AI model. This makes the starter version deterministic and easy to audit. A future extension can replace or augment it with a trained NLP classifier using a labeled dataset.

## Requirements
- Python 3.10+
- Windows, macOS, or Linux

## Run locally (Windows PowerShell)
```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Terminal 1 — API:
```powershell
uvicorn app.main:app --reload
```
Open http://127.0.0.1:8000/docs

Terminal 2 — dashboard:
```powershell
streamlit run dashboard.py
```
Open http://localhost:8501

## Run tests
```powershell
pytest -v
```

## API examples
Create a ticket:
```bash
curl -X POST http://127.0.0.1:8000/tickets \
  -H "Content-Type: application/json" \
  -d '{"customer_name":"Asha Kumar","customer_email":"asha@example.com","subject":"Payment charged twice","description":"I was charged twice and need a refund."}'
```

List tickets:
```bash
curl http://127.0.0.1:8000/tickets
```

Update a ticket:
```bash
curl -X PATCH http://127.0.0.1:8000/tickets/1 \
  -H "Content-Type: application/json" \
  -d '{"status":"Resolved","resolution_note":"Refund initiated"}'
```

## Project structure
```text
ResolveIQ/
├── app/
│   ├── database.py       # SQLite schema and connection
│   ├── main.py           # FastAPI routes and validation
│   └── services.py       # classification, routing and priority rules
├── tests/
│   ├── test_api.py
│   └── test_services.py
├── dashboard.py          # Streamlit support dashboard
├── requirements.txt
├── Dockerfile
└── docker-compose.yml
```

## Architecture
Customer → Streamlit dashboard / REST API → validation → triage engine → SQLite → ticket queue and analytics.

## Important production improvements
Before handling real customer information, add authentication and role-based access, authorization checks, rate limiting, audit logs, encryption, secure secrets management, database migrations, backups, privacy controls, and monitoring. The current project is a local demonstration MVP and should use synthetic data only.

## Suggested next upgrades
1. Train and evaluate an NLP classifier on a documented, labeled dataset.
2. Add login and role-based access for customer, agent, and admin.
3. Implement SLA breach calculations and notifications.
4. Add PostgreSQL and database migrations.
5. Add Docker-based deployment and CI workflow.
