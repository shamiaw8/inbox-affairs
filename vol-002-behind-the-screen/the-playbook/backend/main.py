from contextlib import asynccontextmanager, contextmanager
from pathlib import Path
from typing import Literal
from datetime import date
import os
import sqlite3

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, ConfigDict

DB_PATH = Path(os.getenv(
    "PLAYBOOK_DB",
    str(Path(__file__).with_name("playbook.db"))
))

@contextmanager
def database():
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def initialize():
    with database() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS campaigns (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                department TEXT NOT NULL,
                channel TEXT NOT NULL,
                status TEXT NOT NULL CHECK (
                    status IN (
                        'planned',
                        'in progress',
                        'completed'
                    )
                ),
                due_date TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS metadata (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
        """)

        seeded = conn.execute(
            "SELECT value FROM metadata WHERE key = ?",
            ("seeded",)
        ).fetchone()

        if not seeded:
            conn.executemany("""
                INSERT INTO campaigns
                (name, department, channel, status, due_date)
                VALUES (?, ?, ?, ?, ?)
            """, [
                ("Season opener", "Fan engagement",
                 "Email", "in progress", "2027-09-01"),
                ("Season ticket renewals", "Membership",
                 "Email", "planned", "2027-02-01"),
                ("Stadium concert series", "Entertainment",
                 "Push", "completed", "2026-11-20"),
                ("Rivalry week", "Fan engagement",
                 "Social", "in progress", "2027-10-01")
            ])
            conn.execute(
                "INSERT INTO metadata VALUES (?, ?)",
                ("seeded", "true")
            )

@asynccontextmanager
async def lifespan(app):
    initialize()
    initialize_operations()
    yield

app = FastAPI(
    title="The Playbook API",
    version="1.0.0",
    lifespan=lifespan
)

class Campaign(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )
    name: str = Field(min_length=1, max_length=120)
    department: str = Field(min_length=1, max_length=80)
    channel: Literal["Email", "SMS", "Push", "Social", "Web"]
    status: Literal["planned", "in progress", "completed"]
    due_date: date

@app.get("/api/health")
def health():
    return {"status": "ok"}

@app.get("/api/campaigns")
def list_campaigns():
    with database() as conn:
        rows = conn.execute(
            "SELECT * FROM campaigns ORDER BY id DESC"
        ).fetchall()
        return [dict(row) for row in rows]

@app.get("/api/campaigns/{campaign_id}")
def get_campaign(campaign_id: int):
    with database() as conn:
        row = conn.execute(
            "SELECT * FROM campaigns WHERE id = ?",
            (campaign_id,)
        ).fetchone()

        if row is None:
            raise HTTPException(404, "Campaign not found")

        return dict(row)

@app.post("/api/campaigns", status_code=201)
def create_campaign(campaign: Campaign):
    with database() as conn:
        cursor = conn.execute("""
            INSERT INTO campaigns
            (name, department, channel, status, due_date)
            VALUES (?, ?, ?, ?, ?)
        """, (
            campaign.name,
            campaign.department,
            campaign.channel,
            campaign.status,
            campaign.due_date.isoformat()
        ))
        row = conn.execute(
            "SELECT * FROM campaigns WHERE id = ?",
            (cursor.lastrowid,)
        ).fetchone()
        return dict(row)

@app.put("/api/campaigns/{campaign_id}")
def update_campaign(campaign_id: int, campaign: Campaign):
    with database() as conn:
        cursor = conn.execute("""
            UPDATE campaigns
            SET name = ?, department = ?, channel = ?,
                status = ?, due_date = ?
            WHERE id = ?
        """, (
            campaign.name,
            campaign.department,
            campaign.channel,
            campaign.status,
            campaign.due_date.isoformat(),
            campaign_id
        ))

        if cursor.rowcount == 0:
            raise HTTPException(404, "Campaign not found")

        row = conn.execute(
            "SELECT * FROM campaigns WHERE id = ?",
            (campaign_id,)
        ).fetchone()
        return dict(row)

@app.delete("/api/campaigns/{campaign_id}")
def delete_campaign(campaign_id: int):
    with database() as conn:
        cursor = conn.execute(
            "DELETE FROM campaigns WHERE id = ?",
            (campaign_id,)
        )
        if cursor.rowcount == 0:
            raise HTTPException(404, "Campaign not found")

    return {"deleted": campaign_id}

@app.get("/api/stats")
def stats():
    with database() as conn:
        row = conn.execute("""
            SELECT COUNT(*) AS total,
            COUNT(CASE WHEN status = 'planned'
                       THEN 1 END) AS planned,
            COUNT(CASE WHEN status = 'in progress'
                       THEN 1 END) AS in_progress,
            COUNT(CASE WHEN status = 'completed'
                       THEN 1 END) AS completed
            FROM campaigns
        """).fetchone()
        return dict(row)


from .operations import router as operations_router, initialize_operations
app.include_router(operations_router)


from .analytics import router as analytics_router
app.include_router(analytics_router)


# Production frontend configuration

from fastapi import Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

@app.middleware("http")
async def protect_public_demo(request: Request, call_next):
    if (
        os.getenv("PUBLIC_DEMO") == "1"
        and request.method not in {"GET", "HEAD", "OPTIONS"}
    ):
        return JSONResponse(
            status_code=403,
            content={
                "detail": (
                    "Public portfolio demo is read-only. "
                    "Run locally to test editing features."
                )
            }
        )

    return await call_next(request)

FRONTEND_DIST = (
    Path(__file__).resolve().parent.parent
    / "frontend" / "dist"
)

if FRONTEND_DIST.is_dir():
    app.mount(
        "/",
        StaticFiles(directory=FRONTEND_DIST, html=True),
        name="frontend"
    )
