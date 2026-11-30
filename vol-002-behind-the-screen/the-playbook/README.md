# The Playbook.

An independent full-stack sports marketing operations
application developed as part of Inbox Affairs, Vol. 002.

## Objective

Help sports marketing teams create, organize, update
and monitor campaign records.

## Technology

- React and JavaScript
- HTML and CSS
- Python and FastAPI
- SQLite and SQL
- REST APIs and JSON
- Pytest and HTTPX
- Git and GitHub

## User stories

- As a marketing coordinator, I want to create campaigns
  so I can organize upcoming communications.
- As a department manager, I want to filter campaigns
  by status so I can monitor progress.
- As a campaign owner, I want to update deadlines
  and statuses so records remain accurate.
- As an analyst, I want campaign totals calculated
  from stored records so reporting reflects current data.

## Architecture

React sends HTTP requests to the FastAPI backend.
The backend validates inputs and uses parameterized
SQL queries to interact with a persistent SQLite database.

## Local development

Create a Python virtual environment and install
backend/requirements.txt.

Start the backend:

    python -m uvicorn backend.main:app --port 8001

In a separate terminal, enter the frontend directory:

    npm install
    npm run dev

## API endpoints

GET /api/health
GET /api/campaigns
GET /api/campaigns/{id}
POST /api/campaigns
PUT /api/campaigns/{id}
DELETE /api/campaigns/{id}
GET /api/stats

Interactive API documentation is available at /docs
on the backend server.

## Automated testing

    python -m pytest backend/test_main.py -v

Tests cover CRUD operations, validation, missing records,
aggregation, database persistence and SQL input handling.

## Security considerations

Server-side validation and parameterized SQL queries
are implemented. Database files and virtual environments
are excluded from version control.

## Limitations

This is a local development prototype with fictional data.
Authentication, authorization, audit logging, production
hosting and multi-user concurrency testing are not yet
implemented. Do not expose the development API publicly.

SQLite was selected for portability. Production migration
to PostgreSQL or Microsoft SQL Server is future work.

## Development approach

AI-assisted coding, iterative browser testing,
automated API testing and Git-based version control.

No affiliation with any professional sports organization
is claimed.


## Integrated workspace modules

### 001 - The Playbook

Campaign management with persistent CRUD operations.

### 002 - The War Room

Event operations, employee assignments, task tracking
and relational database management.

Technical documentation: [War Room](docs/war-room.md)

### 003 - The Data Affair

SQL-powered business intelligence, deadline analysis,
department reporting and CSV exports.

Technical documentation: [Data Affair](docs/data-affair.md)

## Full regression suite

    python -m pytest backend/ -v

46 automated backend tests are defined across the
three integrated modules.

## Frontend build

    cd frontend
    npm run build

The frontend development server proxies API requests
to the FastAPI backend on port 8001.
