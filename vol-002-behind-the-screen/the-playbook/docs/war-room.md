# The War Room.

## Overview

A sports event operations management module integrated
with the existing Playbook application.

## Business objective

Provide event coordinators with a centralized workspace
for event planning, task delegation, staffing visibility
and operational readiness tracking.

## User stories

- As an event coordinator, I want to create events
  so I can organize operational responsibilities.

- As a department manager, I want to assign tasks
  to employees so ownership is clearly defined.

- As an operations manager, I want to monitor task
  completion so I can identify unfinished work.

- As a coordinator, I want to filter tasks by event
  and status so I can prioritize outstanding work.

## Technology

React, JavaScript, CSS, Python, FastAPI, SQLite,
SQL, REST APIs, Pytest and Git.

## Database relationships

events.id -> tasks.event_id (one-to-many)
employees.id -> tasks.employee_id (one-to-many)

Foreign keys enforce relational integrity.
Deleting an event cascades to associated tasks.
Employee deletion is restricted by the schema when
dependent tasks exist.

Employee deletion is not exposed through the API.

## API endpoints

GET /api/operations/events
POST /api/operations/events
PUT /api/operations/events/{id}
DELETE /api/operations/events/{id}

GET /api/operations/employees
POST /api/operations/employees

GET /api/operations/tasks
POST /api/operations/tasks
PUT /api/operations/tasks/{id}
PATCH /api/operations/tasks/{id}
DELETE /api/operations/tasks/{id}

## SQL concepts demonstrated

- Primary keys
- Foreign keys
- INNER JOIN
- LEFT JOIN
- GROUP BY
- COUNT and SUM
- CASE expressions
- Indexes
- Parameterized queries
- Cascading deletes
- Database constraints

## Readiness calculation

Readiness = completed tasks / total tasks * 100.

Events without tasks display zero percent readiness.
This is a task completion metric, not a comprehensive
assessment of event safety or operational risk.

## Testing

Run the complete backend test suite:

    python -m pytest backend/ -v

The test suite contains 26 tests across both modules.
Tests use isolated temporary databases.

Build the React frontend:

    cd frontend
    npm run build

## Security and limitations

This is an independent development prototype using
fictional event and employee data.

Authentication, role-based permissions, audit logs,
employee editing and deletion, notifications and
production deployment are not implemented.

Development ports should remain private.

The application does not enforce dependencies between
tasks or require all tasks to be completed before
an event takes place.

## Future enhancements

- Role-based access control
- Audit history
- Employee workload reporting
- Automated deadline notifications
- Database migration management
- Microsoft SQL Server compatibility
