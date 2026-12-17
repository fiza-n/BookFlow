BookFlow

A booking and dispatch backend for plumbing, HVAC and electrical businesses. It is designed to never double-book a technician and never lose a job, even when a worker crashes or an outside service fails.

Status: work in progress (Week 1 of a 12-week build). Features marked "Planned" are not built yet. Nothing here is claimed as proven until it appears in the Results section with a measured number.

The problem

Service businesses that take bookings by phone can end up with missed or incorrect bookings. Two people can be sent to the same slot, a booking can be written down but never passed on, and an outside system can fail halfway through. BookFlow is a backend that makes these failures impossible by design: the database refuses overlapping bookings, repeated requests are safe, and background work survives crashes.

What it does
Feature	Planned for	Status
PostgreSQL running in Docker Compose	Setup	Done
Tables and migrations for businesses, users, technicians, customers, jobs, bookings	Week 1	In progress
CRUD endpoints, seed data, CI	Week 1	Planned
Overlapping bookings blocked by a PostgreSQL range constraint	Week 2	Planned
Idempotency keys (same request twice creates one booking)	Week 2	Planned
User roles and tenant isolation with row-level security	Week 2	Planned
Postgres job queue using FOR UPDATE SKIP LOCKED	Week 3	Planned
Retries with backoff, failed-job queue, duplicate-safe delivery	Week 3	Planned
Structured logs with request IDs	Week 3	Planned
Latency, error rate and queue age metrics, load test, one-page dashboard	Week 4	Planned
Architecture
<img width="1152" height="864" alt="Gemini_Generated_Image" src="https://github.com/user-attachments/assets/ab2159c4-19ea-411d-8bdf-4c0bd6fec012" />


This is the target architecture. Parts that are not built yet are listed as "Planned" above.

How a booking flows

A client sends a request to the FastAPI app. The app checks who the user is, their role and their business (tenant).
The app saves the booking and a background job in PostgreSQL in one transaction, so a booking never exists without its job.
A separate worker claims jobs from the queue. FOR UPDATE SKIP LOCKED means two workers never take the same job.
The worker sends the booking to the field-service system. In this project that system is a fake one that times out, fails and repeats events on purpose.

Where it can fail, and what stops it

Step	What can go wrong	Protection
1	A business reads another business's data	Tenant check and row-level security
2	Two people book the same slot	Overlap constraint in the database
2	The same request arrives twice	Idempotency key
2	Booking saved but its job is not	Both saved in one transaction
3	Two workers take the same job	FOR UPDATE SKIP LOCKED
3	The worker crashes mid-job	The job stays in PostgreSQL and is claimed again
4	The outside service is slow or down	Timeout, retries with backoff, then a failed-job queue
4	The outside service repeats an event	Duplicate-safe handling


Design decisions
Every table has a business_id. Each business is a tenant. Row-level security (Week 2) uses this column so one business can never read another's data.
Customers are records, not users. A customer does not log in. Bookings are created by staff, as in businesses that take bookings by phone.
Staff roles: admin, dispatcher and technician. Role says what a user may do; business_id says whose data they may see.
A technician may or may not log in. technicians.user_id is optional.
Jobs and bookings are separate. A job is the work to be done. A booking is a technician and a time slot. One job can have more than one booking, for example after a cancellation.
Double-booking is blocked in the database, not only in application code.
Credentials stay out of the code. Settings come from environment variables, and only .env.example is committed.
Tech stack

Python 3.12, FastAPI, PostgreSQL, SQLAlchemy, Alembic, Pydantic, pytest, Docker Compose, GitHub Actions. TypeScript and React for the dashboard (Week 4).

Getting started

Requirements: Python 3.12, Docker Desktop and Git.

powershell
# 1. Clone
git clone https://github.com/<your-username>/bookflow.git
cd bookflow

# 2. Create and activate a virtual environment (Python 3.12)
py -3.12 -m venv .venv
.venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Create your settings file, then edit the values
copy .env.example .env

# 5. Start PostgreSQL
docker compose up -d
docker compose ps

On macOS or Linux, use python3.12 -m venv .venv and source .venv/bin/activate.

Settings (.env). Copy .env.example and set your own values. Do not commit .env.

POSTGRES_USER=bookflow
POSTGRES_PASSWORD=change-me
POSTGRES_DB=bookflow
DATABASE_URL=postgresql+psycopg2://bookflow:change-me@localhost:5432/bookflow
SECRET_KEY=change-me

Use the same user, password and database name in DATABASE_URL as in the POSTGRES_* values. To generate a secret key:

powershell
python -c "import secrets; print(secrets.token_hex(32))"

Check the database connection (run from the project root with the virtual environment active):

powershell
python -c "from sqlalchemy import text; from core.db import engine; print(engine.connect().execute(text('select 1')).scalar())"

It should print 1.

Running the API, migrations and tests will be added to this section as they are built. The Week 1 goal is a single command that starts the whole app.

Project structure
bookflow/
├── core/
│   ├── config.py        # settings read from .env
│   └── db.py            # engine, session, Base
├── models/              # SQLAlchemy models
│   ├── business.py
│   ├── user.py
│   └── technician.py
├── docker-compose.yml   # PostgreSQL (app and worker are added later)
├── .env.example
└── requirements.txt

Planned additions: migrations/ (Alembic), API routes, schemas, worker/, tests/, a fake field-service API, a dashboard and a load test.


[ ] The test with 50 simultaneous requests passes 20 times in a row.
[ ] The worker-crash and duplicate-delivery tests pass in CI.
[ ] Tenant-isolation tests use a database role that can't bypass row-level security.
[ ] Someone else can run BookFlow using only this README.
[ ] The booking flow can be drawn and its failure points explained without notes.
Results

Not measured yet. This section will be filled in after the load test and the concurrency tests, using only measured numbers.

Test	Result
50 simultaneous requests for one slot	Not run yet
Worker killed mid-job	Not run yet
Repeated deliveries to the fake API	Not run yet
p95 latency	Not measured yet (will state the request rate and the hardware used)
Feedback from users

To be added: what two businesses that take bookings by phone said about their last missed or incorrect booking, and what changed after they saw the demo.

Known limits
All data is made up. No real customer data is used.
The field-service system is a fake API built for testing, not a real integration.
Load tests run on a single development machine. They show how this project behaves, not how a large production system would.
This is a learning project, not a production-ready product.
