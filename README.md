# DeepDraft
AI-powered brand-adaptive content generation platform (FYP, COMSATS Lahore).
Team: Zebulun Rafaqat Masih, Umair Ameer Hamza, Muhammad Sohaib Liaqat.

## Running the backend
cd backend
python -m venv .venv
.venv\Scripts\activate          (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
copy .env.example .env          (macOS/Linux: cp .env.example .env)
uvicorn app.main:app --reload   -> http://localhost:8000/api/health
pytest -q
## Database (PostgreSQL in Docker)

1. Install Docker Desktop (Windows: WSL 2 backend).
2. From the repo root: `copy .env.example .env` (macOS/Linux: `cp .env.example .env`)
3. Start: `docker compose up -d`
4. Check: `docker compose ps` (wait for `healthy`)
5. Open psql: `docker exec -it deepdraft-db psql -U deepdraft -d deepdraft`
6. Create the test database once: `docker exec -it deepdraft-db psql -U deepdraft -d deepdraft -c "CREATE DATABASE deepdraft_test;"`
7. Stop (data kept): `docker compose stop`

**Never run `docker compose down -v`.** It deletes the database volume.

Backup: `docker exec deepdraft-db pg_dump -U deepdraft deepdraft > backup.sql`

If Docker does not work on your laptop, install PostgreSQL 16 directly and use the same `DATABASE_URL`.

After every pull that adds a migration, run alembic upgrade head from backend/.