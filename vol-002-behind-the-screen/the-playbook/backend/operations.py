from datetime import date
from typing import Literal
import sqlite3

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, ConfigDict

from .main import database

router = APIRouter(
    prefix="/api/operations",
    tags=["Event operations"]
)

def initialize_operations():
    with database() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                event_date TEXT NOT NULL,
                venue TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS employees (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                department TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_id INTEGER NOT NULL,
                employee_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                priority TEXT NOT NULL CHECK (
                    priority IN ('low','medium','high')
                ),
                status TEXT NOT NULL CHECK (
                    status IN ('pending','in progress','completed')
                ),
                due_date TEXT NOT NULL,
                FOREIGN KEY(event_id) REFERENCES events(id)
                    ON DELETE CASCADE,
                FOREIGN KEY(employee_id) REFERENCES employees(id)
                    ON DELETE RESTRICT
            );

            CREATE INDEX IF NOT EXISTS idx_tasks_event
                ON tasks(event_id);

            CREATE INDEX IF NOT EXISTS idx_tasks_employee
                ON tasks(employee_id);
        """)

        seeded = conn.execute(
            "SELECT value FROM metadata WHERE key = ?",
            ("operations_seeded",)
        ).fetchone()

        if seeded:
            return

        event_ids = []
        for event in [
            ("Season opener", "2027-09-12", "Main stadium"),
            ("Fan appreciation day", "2027-10-10", "Fan plaza"),
            ("Stadium concert", "2027-11-06", "Main stadium")
        ]:
            cursor = conn.execute("""
                INSERT INTO events(name,event_date,venue)
                VALUES (?,?,?)
            """, event)
            event_ids.append(cursor.lastrowid)

        employee_ids = []
        for employee in [
            ("Alex Morgan", "Marketing"),
            ("Jordan Lee", "IT operations"),
            ("Taylor Brooks", "Guest services"),
            ("Casey Reed", "Event operations")
        ]:
            cursor = conn.execute("""
                INSERT INTO employees(name,department)
                VALUES (?,?)
            """, employee)
            employee_ids.append(cursor.lastrowid)

        conn.executemany("""
            INSERT INTO tasks
            (event_id,employee_id,title,priority,status,due_date)
            VALUES (?,?,?,?,?,?)
        """, [
            (event_ids[0], employee_ids[2],
             "Verify mobile ticketing",
             "high", "completed", "2027-09-10"),

            (event_ids[0], employee_ids[0],
             "Approve pregame email",
             "medium", "completed", "2027-09-09"),

            (event_ids[0], employee_ids[1],
             "Test stadium displays",
             "high", "in progress", "2027-09-11"),

            (event_ids[0], employee_ids[3],
             "Confirm staffing assignments",
             "high", "pending", "2027-09-10"),

            (event_ids[0], employee_ids[0],
             "Review postgame communications",
             "low", "pending", "2027-09-12")
        ])

        conn.execute(
            "INSERT INTO metadata VALUES (?,?)",
            ("operations_seeded", "true")
        )


class InputModel(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )


class Event(InputModel):
    name: str = Field(min_length=1, max_length=120)
    event_date: date
    venue: str = Field(min_length=1, max_length=120)


class Employee(InputModel):
    name: str = Field(min_length=1, max_length=100)
    department: str = Field(min_length=1, max_length=100)


class Task(InputModel):
    event_id: int = Field(gt=0)
    employee_id: int = Field(gt=0)
    title: str = Field(min_length=1, max_length=150)
    priority: Literal["low","medium","high"]
    status: Literal["pending","in progress","completed"]
    due_date: date


class TaskStatus(InputModel):
    status: Literal["pending","in progress","completed"]


@router.get("/events")
def events():
    with database() as conn:
        rows = conn.execute("""
            SELECT e.*,
                COUNT(t.id) AS task_count,
                SUM(CASE WHEN t.status = 'completed'
                    THEN 1 ELSE 0 END) AS completed
            FROM events e
            LEFT JOIN tasks t ON t.event_id = e.id
            GROUP BY e.id
            ORDER BY e.event_date
        """).fetchall()

        result = []
        for row in rows:
            item = dict(row)
            item["readiness"] = (
                round(item["completed"] /
                      item["task_count"] * 100, 1)
                if item["task_count"] else 0
            )
            result.append(item)

        return result


@router.post("/events", status_code=201)
def create_event(event: Event):
    with database() as conn:
        cursor = conn.execute("""
            INSERT INTO events(name,event_date,venue)
            VALUES (?,?,?)
        """, (
            event.name,
            event.event_date.isoformat(),
            event.venue
        ))
        return {"id": cursor.lastrowid}


@router.put("/events/{event_id}")
def update_event(event_id: int, event: Event):
    with database() as conn:
        cursor = conn.execute("""
            UPDATE events
            SET name=?,event_date=?,venue=?
            WHERE id=?
        """, (
            event.name,
            event.event_date.isoformat(),
            event.venue,
            event_id
        ))
        if cursor.rowcount == 0:
            raise HTTPException(404, "Event not found")
        return {"id": event_id}


@router.delete("/events/{event_id}")
def delete_event(event_id: int):
    with database() as conn:
        cursor = conn.execute(
            "DELETE FROM events WHERE id=?",
            (event_id,)
        )
        if cursor.rowcount == 0:
            raise HTTPException(404, "Event not found")
        return {"deleted": event_id}


@router.get("/employees")
def employees():
    with database() as conn:
        rows = conn.execute("""
            SELECT e.*,
                COUNT(t.id) AS assigned_tasks,
                SUM(CASE WHEN t.status != 'completed'
                    THEN 1 ELSE 0 END) AS open_tasks
            FROM employees e
            LEFT JOIN tasks t ON t.employee_id=e.id
            GROUP BY e.id
            ORDER BY e.name
        """).fetchall()
        return [dict(row) for row in rows]


@router.post("/employees", status_code=201)
def create_employee(employee: Employee):
    with database() as conn:
        cursor = conn.execute("""
            INSERT INTO employees(name,department)
            VALUES (?,?)
        """, (employee.name, employee.department))
        return {"id": cursor.lastrowid}


@router.get("/tasks")
def tasks(event_id: int | None = None):
    with database() as conn:
        query = """
            SELECT t.*, e.name AS event_name,
                emp.name AS employee_name,
                emp.department
            FROM tasks t
            JOIN events e ON t.event_id=e.id
            JOIN employees emp ON t.employee_id=emp.id
        """
        params = []

        if event_id is not None:
            query += " WHERE t.event_id=?"
            params.append(event_id)

        query += """
            ORDER BY CASE t.priority
                WHEN 'high' THEN 1
                WHEN 'medium' THEN 2
                ELSE 3 END,
                t.due_date
        """

        return [
            dict(row)
            for row in conn.execute(query, params).fetchall()
        ]


def task_values(task):
    return (
        task.event_id,
        task.employee_id,
        task.title,
        task.priority,
        task.status,
        task.due_date.isoformat()
    )


@router.post("/tasks", status_code=201)
def create_task(task: Task):
    try:
        with database() as conn:
            cursor = conn.execute("""
                INSERT INTO tasks
                (event_id,employee_id,title,priority,status,due_date)
                VALUES (?,?,?,?,?,?)
            """, task_values(task))
            return {"id": cursor.lastrowid}
    except sqlite3.IntegrityError:
        raise HTTPException(
            400, "Invalid event or employee reference"
        )


@router.put("/tasks/{task_id}")
def update_task(task_id: int, task: Task):
    try:
        with database() as conn:
            cursor = conn.execute("""
                UPDATE tasks
                SET event_id=?,employee_id=?,title=?,
                    priority=?,status=?,due_date=?
                WHERE id=?
            """, (*task_values(task), task_id))

            if cursor.rowcount == 0:
                raise HTTPException(404, "Task not found")

            return {"id": task_id}
    except sqlite3.IntegrityError:
        raise HTTPException(
            400, "Invalid event or employee reference"
        )


@router.patch("/tasks/{task_id}")
def update_status(task_id: int, task: TaskStatus):
    with database() as conn:
        cursor = conn.execute("""
            UPDATE tasks SET status=? WHERE id=?
        """, (task.status, task_id))

        if cursor.rowcount == 0:
            raise HTTPException(404, "Task not found")

        return {"id": task_id, "status": task.status}


@router.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    with database() as conn:
        cursor = conn.execute(
            "DELETE FROM tasks WHERE id=?",
            (task_id,)
        )

        if cursor.rowcount == 0:
            raise HTTPException(404, "Task not found")

        return {"deleted": task_id}
