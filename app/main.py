from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from app.database import get_connection, init_db
from app.services import classify_ticket, clean_text, sla_deadline

app = FastAPI(title="ResolveIQ API", version="1.0.0",
              description="Customer complaint intake, triage and support tracking API.")

class TicketCreate(BaseModel):
    customer_name: str = Field(min_length=2, max_length=100)
    customer_email: EmailStr
    subject: str = Field(min_length=4, max_length=160)
    description: str = Field(min_length=10, max_length=5000)

class TicketUpdate(BaseModel):
    status: Optional[str] = None
    resolution_note: Optional[str] = None

@app.on_event("startup")
def startup():
    init_db()

@app.get("/")
def health():
    return {"service": "ResolveIQ", "status": "running", "docs": "/docs"}

@app.post("/tickets", status_code=201)
def create_ticket(payload: TicketCreate):
    analysis = classify_ticket(payload.subject, payload.description)
    with get_connection() as conn:
        cur = conn.execute("""
            INSERT INTO tickets (customer_name, customer_email, subject, description,
            category, sentiment, priority, assigned_team)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (clean_text(payload.customer_name, "customer_name"), str(payload.customer_email),
              clean_text(payload.subject, "subject"), clean_text(payload.description, "description"),
              analysis["category"], analysis["sentiment"], analysis["priority"], analysis["assigned_team"]))
        conn.commit()
        ticket_id = cur.lastrowid
    return {"ticket_id": ticket_id, **analysis, "sla_hours": {"High": 4, "Medium": 24, "Low": 72}[analysis["priority"]]}

@app.get("/tickets")
def list_tickets(status: Optional[str] = None, priority: Optional[str] = None,
                 limit: int = Query(100, ge=1, le=500)):
    query = "SELECT * FROM tickets WHERE 1=1"
    params = []
    if status:
        query += " AND status = ?"; params.append(status)
    if priority:
        query += " AND priority = ?"; params.append(priority)
    query += " ORDER BY created_at DESC LIMIT ?"; params.append(limit)
    with get_connection() as conn:
        rows = conn.execute(query, params).fetchall()
    return [dict(row) for row in rows]

@app.get("/tickets/{ticket_id}")
def get_ticket(ticket_id: int):
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
    if not row:
        raise HTTPException(404, "Ticket not found")
    return dict(row)

@app.patch("/tickets/{ticket_id}")
def update_ticket(ticket_id: int, payload: TicketUpdate):
    allowed = {"Open", "In Progress", "Resolved", "Closed"}
    if payload.status is not None and payload.status not in allowed:
        raise HTTPException(400, f"status must be one of {sorted(allowed)}")
    with get_connection() as conn:
        existing = conn.execute("SELECT id FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
        if not existing:
            raise HTTPException(404, "Ticket not found")
        conn.execute("""
            UPDATE tickets SET status = COALESCE(?, status),
            resolution_note = COALESCE(?, resolution_note), updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (payload.status, payload.resolution_note, ticket_id))
        conn.commit()
        row = conn.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
    return dict(row)

@app.get("/analytics/summary")
def analytics_summary():
    with get_connection() as conn:
        total = conn.execute("SELECT COUNT(*) n FROM tickets").fetchone()["n"]
        statuses = {r["status"]: r["n"] for r in conn.execute("SELECT status, COUNT(*) n FROM tickets GROUP BY status")}
        priorities = {r["priority"]: r["n"] for r in conn.execute("SELECT priority, COUNT(*) n FROM tickets GROUP BY priority")}
        categories = {r["category"]: r["n"] for r in conn.execute("SELECT category, COUNT(*) n FROM tickets GROUP BY category")}
    return {"total_tickets": total, "by_status": statuses, "by_priority": priorities, "by_category": categories}
