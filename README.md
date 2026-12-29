# Sentinel

A multi-user uptime monitor. Register a URL and a check interval; Sentinel checks it on a schedule, stores every result, opens an incident when the site goes down, and emails you when it goes down and when it recovers.

I built it to get real experience with background work and failure handling, not another CRUD app. The interesting problems weren't the endpoints. They were making sure a slow check is never run twice, and that one outage sends one alert, not twenty.

## How it works

1. A user registers a monitor (URL + check interval) through the API.
2. Every 10 seconds, a Celery Beat task scans PostgreSQL for monitors whose next check is due.
3. Each due monitor is **claimed at dispatch time** (its next check time is moved forward before the task is queued), so a check that is still running is never picked up a second time.
4. Celery workers take the checks off the Redis queue, make the HTTP request and write a result row.
5. On a status change, Sentinel opens or closes an incident and sends one email: one when the site goes down, one when it recovers.

```
FastAPI ──► PostgreSQL ◄── Celery workers ◄── Redis ◄── Celery Beat (every 10 s)
                                 │
                                 └──► SMTP email on DOWN / recovery
```

## API

| Method | Path | What it does |
|---|---|---|
| GET | `/` | Service info |
| POST | `/v1/auth/register` | Create an account |
| POST | `/v1/auth/login` | Get a JWT access token |
| GET | `/v1/auth/profile` | Current user |
| POST | `/v1/monitors/` | Create a monitor |
| GET | `/v1/monitors/` | List your monitors |
| GET | `/v1/monitors/{id}/check` | Run a check on one monitor now |
| GET | `/v1/health` | Readiness check: 200 if the database is reachable, 503 if not |

Interactive docs at `/docs` once it's running.

## Stack

FastAPI · SQLAlchemy · Pydantic · PostgreSQL · Alembic · Celery · Redis · JWT (python-jose) · Argon2 password hashing · pytest · Docker Compose

Four tables: `users`, `monitors`, `CheckResult`, `incidents`.

## Running it

```bash
git clone https://github.com/YSR99/Sentinel_uptime_monitor.git
cd Sentinel_uptime_monitor
cp .env.example .env        # fill in your own values
docker compose up --build -d
docker compose run --rm api alembic upgrade head   # create the tables
```

This starts four containers: the API on port 8000, PostgreSQL (host port 5433), Redis, and a Celery worker with the scheduler embedded. The images run as a non-root user.

Tests:

```bash
pytest
```

## Known issues

- A brand-new monitor starts in an `UNKNOWN` state. If its very first check fails, it goes `UNKNOWN → DOWN` without opening an incident or sending an alert, because both currently trigger only on `UP → DOWN`. Fix in progress.

## What's next

- Fix the `UNKNOWN → DOWN` alert gap
- Deploy it publicly
- Delete/pause monitors, and endpoints for incidents and check history
- More test coverage beyond the health endpoint

---

Yuvraj Rana · [LinkedIn](https://www.linkedin.com/in/yuvraj-rana-99wsrn/) · yuvrjofficial@gmail.com
