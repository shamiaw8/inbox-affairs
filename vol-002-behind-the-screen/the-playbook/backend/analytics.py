from datetime import date
from fastapi import APIRouter
from .main import database

router = APIRouter(
    prefix="/api/analytics",
    tags=["Analytics and reporting"]
)


@router.get("/report")
def report(as_of: date | None = None):
    cutoff = (as_of or date.today()).isoformat()

    with database() as conn:
        campaign_summary = dict(conn.execute("""
            SELECT
                COUNT(*) AS total,
                COUNT(CASE WHEN status = 'planned'
                    THEN 1 END) AS planned,
                COUNT(CASE WHEN status = 'in progress'
                    THEN 1 END) AS in_progress,
                COUNT(CASE WHEN status = 'completed'
                    THEN 1 END) AS completed,
                COUNT(CASE WHEN status != 'completed'
                    AND due_date < ?
                    THEN 1 END) AS overdue
            FROM campaigns
        """, (cutoff,)).fetchone())

        task_summary = dict(conn.execute("""
            SELECT
                COUNT(*) AS total,
                COUNT(CASE WHEN status = 'pending'
                    THEN 1 END) AS pending,
                COUNT(CASE WHEN status = 'in progress'
                    THEN 1 END) AS in_progress,
                COUNT(CASE WHEN status = 'completed'
                    THEN 1 END) AS completed,
                COUNT(CASE WHEN status != 'completed'
                    THEN 1 END) AS open,
                COUNT(CASE WHEN status != 'completed'
                    AND due_date < ?
                    THEN 1 END) AS overdue,
                COUNT(CASE WHEN status != 'completed'
                    AND priority = 'high'
                    THEN 1 END) AS high_priority_open
            FROM tasks
        """, (cutoff,)).fetchone())

        task_summary["completion_rate"] = (
            round(
                task_summary["completed"] /
                task_summary["total"] * 100, 2
            )
            if task_summary["total"] else 0
        )

        departments = [
            dict(row) for row in conn.execute("""
                WITH department_totals AS (
                    SELECT
                        e.department,
                        COUNT(DISTINCT e.id) AS employees,
                        COUNT(t.id) AS assigned,
                        SUM(CASE WHEN t.status = 'completed'
                            THEN 1 ELSE 0 END) AS completed,
                        SUM(CASE WHEN t.status != 'completed'
                            THEN 1 ELSE 0 END) AS open,
                        SUM(CASE WHEN t.status != 'completed'
                            AND t.due_date < ?
                            THEN 1 ELSE 0 END) AS overdue
                    FROM employees e
                    LEFT JOIN tasks t ON t.employee_id = e.id
                    GROUP BY e.department
                )
                SELECT *,
                    CASE WHEN assigned = 0 THEN 0
                    ELSE ROUND(
                        completed * 100.0 / assigned, 2
                    ) END AS completion_rate
                FROM department_totals
                ORDER BY assigned DESC, department
            """, (cutoff,)).fetchall()
        ]

        workload = [
            dict(row) for row in conn.execute("""
                SELECT
                    e.id,
                    e.name,
                    e.department,
                    COUNT(t.id) AS assigned,
                    SUM(CASE WHEN t.status = 'completed'
                        THEN 1 ELSE 0 END) AS completed,
                    SUM(CASE WHEN t.status != 'completed'
                        THEN 1 ELSE 0 END) AS open,
                    SUM(CASE WHEN t.status != 'completed'
                        AND t.due_date < ?
                        THEN 1 ELSE 0 END) AS overdue
                FROM employees e
                LEFT JOIN tasks t ON t.employee_id = e.id
                GROUP BY e.id
                ORDER BY open DESC, e.name
            """, (cutoff,)).fetchall()
        ]

        events = [
            dict(row) for row in conn.execute("""
                SELECT
                    e.id,
                    e.name,
                    e.event_date,
                    COUNT(t.id) AS assigned,
                    SUM(CASE WHEN t.status = 'completed'
                        THEN 1 ELSE 0 END) AS completed,
                    SUM(CASE WHEN t.status != 'completed'
                        AND t.due_date < ?
                        THEN 1 ELSE 0 END) AS overdue,
                    CASE WHEN COUNT(t.id) = 0 THEN 0
                    ELSE ROUND(
                        SUM(CASE WHEN t.status = 'completed'
                            THEN 1 ELSE 0 END)
                        * 100.0 / COUNT(t.id), 2
                    ) END AS readiness
                FROM events e
                LEFT JOIN tasks t ON t.event_id = e.id
                GROUP BY e.id
                ORDER BY e.event_date
            """, (cutoff,)).fetchall()
        ]

        overdue_tasks = [
            dict(row) for row in conn.execute("""
                SELECT
                    t.id,
                    t.title,
                    t.priority,
                    t.status,
                    t.due_date,
                    e.name AS event,
                    emp.name AS employee,
                    emp.department,
                    CAST(
                        julianday(?) - julianday(t.due_date)
                        AS INTEGER
                    ) AS days_overdue
                FROM tasks t
                JOIN events e ON t.event_id = e.id
                JOIN employees emp ON t.employee_id = emp.id
                WHERE t.status != 'completed'
                    AND t.due_date < ?
                ORDER BY days_overdue DESC, t.id
            """, (cutoff, cutoff)).fetchall()
        ]

        channels = [
            dict(row) for row in conn.execute("""
                SELECT
                    channel,
                    COUNT(*) AS total,
                    COUNT(CASE WHEN status = 'completed'
                        THEN 1 END) AS completed
                FROM campaigns
                GROUP BY channel
                ORDER BY total DESC, channel
            """).fetchall()
        ]

        overdue_campaigns = [
            dict(row) for row in conn.execute("""
                SELECT
                    id, name, department, channel,
                    status, due_date,
                    CAST(
                        julianday(?) - julianday(due_date)
                        AS INTEGER
                    ) AS days_overdue
                FROM campaigns
                WHERE status != 'completed'
                    AND due_date < ?
                ORDER BY days_overdue DESC, id
            """, (cutoff, cutoff)).fetchall()
        ]

        return {
            "as_of": cutoff,
            "campaigns": campaign_summary,
            "tasks": task_summary,
            "event_count": len(events),
            "employee_count": len(workload),
            "departments": departments,
            "workload": workload,
            "events": events,
            "channels": channels,
            "overdue_tasks": overdue_tasks,
            "overdue_campaigns": overdue_campaigns
        }
