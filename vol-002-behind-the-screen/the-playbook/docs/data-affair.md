# The Data Affair.

## Overview

A business intelligence and reporting module integrated
with the Playbook sports operations application.

The dashboard queries the same SQLite database used
by the campaign management and event operations modules.

## Business objective

Provide operational visibility into campaign progress,
employee assignments, event readiness and overdue work.

## User stories

- As an operations manager, I want to monitor outstanding
  tasks so I can identify unfinished responsibilities.

- As a marketing manager, I want to review campaign
  distribution by channel and status.

- As a department manager, I want to understand assigned
  workloads and task completion counts.

- As an analyst, I want to export reporting data for
  additional analysis in spreadsheet applications.

## Technology

React, JavaScript, Python, FastAPI, SQLite, SQL,
REST APIs, JSON, CSV and Pytest.

## API endpoint

GET /api/analytics/report

Optional query parameter:

    as_of=YYYY-MM-DD

The parameter defines the reference date for deadline
calculations. It does not reconstruct historical states.

## Metric definitions

Total campaigns:
Count of all campaign records.

Total events:
Count of all event records.

Open tasks:
Tasks whose status is not completed.

Task completion rate:
Completed tasks divided by total tasks, multiplied by 100.

Overdue tasks:
Incomplete tasks with due dates before the reference date.

Overdue campaigns:
Incomplete campaigns with due dates before the reference date.

High-priority open tasks:
Incomplete tasks classified as high priority.

Department completion rate:
Completed tasks assigned to employees in the department
divided by all tasks assigned to that department.

Event readiness:
Completed event tasks divided by total event tasks.

Days overdue:
Reference date minus the due date, measured in days.

Zero denominators return zero percent.

## SQL concepts demonstrated

- Common table expressions (CTEs)
- INNER JOIN and LEFT JOIN
- GROUP BY and aggregate functions
- COUNT DISTINCT
- Conditional aggregation with CASE
- Date arithmetic using julianday
- NULL handling through conditional expressions
- Parameterized SQL queries
- Division-by-zero prevention

## Reporting behavior

The dashboard retrieves current application records
when opened or manually refreshed.

Department filters apply to department, employee and
overdue detail tables, not organization-wide KPIs.

CSV exports reflect the displayed detail table records.
CSV values are escaped and formula-like text is prefixed
to reduce spreadsheet formula injection risk.

## Testing

    python -m pytest backend/ -v

The analytics module adds 20 automated tests covering
aggregation, deadline boundaries, empty datasets,
relational reporting and cross-module updates.

The combined backend test suite contains 46 tests.

## Limitations

All underlying records are fictional.

No historical status snapshots, scheduled reports,
authentication, role-based permissions or external
business intelligence integrations are implemented.

Completion rates are not measures of employee quality,
productivity or comprehensive operational safety.

Campaign and event records are reported together but
are not directly linked by a database foreign key.

The application is intended for local development and
portfolio demonstration, not production use.
