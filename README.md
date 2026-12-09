# DeepDraft
AI-powered brand-adaptive content generation platform (FYP, COMSATS Lahore).
Team: Zebulun Rafaqat Masih, Umair Ameer Hamza, Muhammad Sohaib Liaqat.

## Running the backend (Windows; macOS/Linux commands in brackets)

### 1. Database (PostgreSQL 16 in Docker)
1. Install Docker Desktop (Windows: WSL 2 backend) and open it.
2. From the repo root: `copy .env.example .env` (`cp .env.example .env`)
3. Start: `docker compose up -d`, then `docker compose ps` until it shows `healthy`.
4. Create the test database once:
   `docker exec -it deepdraft-db psql -U deepdraft -d deepdraft -c "CREATE DATABASE deepdraft_test;"`
5. Stop (data kept): `docker compose stop`

**Never run `docker compose down -v`.** It deletes the database volume.
Backup: `docker exec deepdraft-db pg_dump -U deepdraft deepdraft > backup.sql`
If Docker does not work, install PostgreSQL 16 directly and use the same `DATABASE_URL`.

### 2. Backend
```
cd backend
python -m venv .venv
.venv\Scripts\activate            (source .venv/bin/activate)
pip install -r requirements.txt
copy .env.example .env            (cp .env.example .env)
alembic upgrade head
python ..\scripts\seed.py         (python ../scripts/seed.py)  # two fictional demo brands
uvicorn app.main:app --reload
```
- Health: http://localhost:8000/api/health → `{"status":"ok","db":"ok"}`
- API docs: http://localhost:8000/docs

Run `alembic upgrade head` after every pull that adds a migration.

### 3. Tests
From `backend/`, with Docker running: `pytest -q`. Tests use the `deepdraft_test` database and the mock LLM; they never call a real API.

### 4. LLM provider
`backend/.env` → `LLM_PROVIDER=mock` (default, free, deterministic) or `gemini`
(needs `LLM_MODEL` and `LLM_API_KEY`; restart uvicorn after changing `.env`).
`MOCK_FAIL=timeout` (or `rate_limited`, `invalid_response`) simulates provider failures.
Only fictional demo brands are sent to Gemini.

### Troubleshooting
| Symptom | Fix |
|---|---|
| Tests hang, then `connection timeout expired` | Docker/PostgreSQL is not running: `docker compose up -d` |
| `db: "unavailable"` in /api/health | Same as above, or wrong `DATABASE_URL` |
| Generate returns 502 `auth_failed` | Missing/invalid `LLM_API_KEY` |
| Generate returns 502 `rate_limited` | Free-tier quota hit; wait or switch to `mock` |