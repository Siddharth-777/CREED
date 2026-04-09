# CREED
**The platform that turns skills into careers**

Education-to-Industry Bridge System — a FastAPI backend that lets users register, build a profile, and list their skills, backed by Supabase (PostgreSQL).

---

## Table of Contents

1. [Prerequisites](#1-prerequisites)
2. [Clone the repo](#2-clone-the-repo)
3. [Create a virtual environment](#3-create-a-virtual-environment)
4. [Install dependencies](#4-install-dependencies)
5. [Set up Supabase](#5-set-up-supabase)
6. [Fill in the .env file](#6-fill-in-the-env-file)
7. [Run the server](#7-run-the-server)
8. [Test the API in Swagger UI](#8-test-the-api-in-swagger-ui)
9. [API Reference](#9-api-reference)

---

## 1. Prerequisites

Make sure you have these installed before starting:

| Tool | Version | Check |
|------|---------|-------|
| Python | 3.10+ | `python --version` |
| pip | latest | `pip --version` |
| Git | any | `git --version` |

---

## 2. Clone the repo

```bash
git clone https://github.com/your-username/creed.git
cd creed
```

---

## 3. Create a virtual environment

```bash
# Create
python -m venv venv

# Activate — Windows
venv\Scripts\activate

# Activate — Mac/Linux
source venv/bin/activate
```

You should see `(venv)` at the start of your terminal prompt.

---

## 4. Install dependencies

```bash
pip install -r requirements.txt
```

---

## 5. Set up Supabase

You need a free Supabase project to get your database URL.

### Step 1 — Create a project
1. Go to [https://supabase.com](https://supabase.com) and sign in.
2. Click **New Project**.
3. Fill in:
   - **Name**: `creed` (or anything you like)
   - **Database Password**: choose a strong password — **save this, you will need it**
   - **Region**: pick the one closest to you
4. Click **Create new project** and wait ~1 minute for it to provision.

### Step 2 — Get your connection string
1. In your Supabase project, go to **Project Settings** (gear icon, bottom-left).
2. Click **Database** in the left sidebar.
3. Scroll down to **Connection string**.
4. Select the **URI** tab.
5. Copy the string. It looks like this:

```
postgresql://postgres:[YOUR-PASSWORD]@db.xxxxxxxxxxxx.supabase.co:5432/postgres
```

6. Replace `[YOUR-PASSWORD]` with the database password you set in Step 1.

> **Note:** Do not use the connection pooler URL (port 6543). Use the direct connection (port 5432) for SQLAlchemy.

---

## 6. Fill in the .env file

Open `.env` in the project root. It looks like this:

```
DATABASE_URL=postgresql://postgres:<password>@<host>:<port>/<db>
SECRET_KEY=supersecretkey
ALGORITHM=HS256
```

Replace each placeholder:

### `DATABASE_URL`
Paste the full URI you copied from Supabase in Step 5.

```
DATABASE_URL=postgresql://postgres:myStrongPass123@db.abcdefghij.supabase.co:5432/postgres
```

### `SECRET_KEY`
Replace `supersecretkey` with any long random string. This signs your JWT tokens — keep it private.

Generate one in your terminal:
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Then paste the output:
```
SECRET_KEY=a3f8c2e1d94b6f7e0a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3
```

### `ALGORITHM`
Leave this as-is:
```
ALGORITHM=HS256
```

### Final `.env` should look like:

```
DATABASE_URL=postgresql://postgres:myStrongPass123@db.abcdefghij.supabase.co:5432/postgres
SECRET_KEY=a3f8c2e1d94b6f7e0a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3
ALGORITHM=HS256
```

> **Never commit `.env` to git.** It is already in `.gitignore`.

---

## 7. Run the server

From the project root (the `CREED/` folder):

```bash
uvicorn app.main:app --reload
```

Expected output:

```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

All database tables (`users`, `profiles`, `skills`, `user_skills`) are created automatically on first startup — no migrations needed.

---

## 8. Test the API in Swagger UI

Open your browser and go to:

```
http://localhost:8000/docs
```

### Full end-to-end flow in Swagger:

#### Step 1 — Register
- Expand **POST /register**
- Click **Try it out**
- Fill in the request body:
```json
{
  "name": "Alice Smith",
  "email": "alice@example.com",
  "password": "secret123",
  "role": "student"
}
```
- Click **Execute** — you should get a `201` response with your user.

#### Step 2 — Log in and get a token
- Expand **POST /login**
- Click **Try it out**
- Fill in:
```json
{
  "email": "alice@example.com",
  "password": "secret123"
}
```
- Click **Execute** — copy the `access_token` from the response.

#### Step 3 — Authorize Swagger
- Click the **Authorize** button (top-right of the Swagger page, looks like a lock).
- In the **BearerAuth** field, paste your `access_token`.
- Click **Authorize**, then **Close**.

All protected endpoints now have a lock icon and will send your token automatically.

#### Step 4 — Create a profile
- Expand **POST /profile**
- Click **Try it out**
- Fill in:
```json
{
  "bio": "Passionate about ML and education tech.",
  "education": "B.Tech Computer Science",
  "experience_level": "intermediate"
}
```
- Click **Execute** — you should get a `201` response.

#### Step 5 — Get your profile
- Expand **GET /profile/me**
- Click **Try it out** → **Execute**
- You should see your profile data.

#### Step 6 — Add a skill
- Expand **POST /skills**
- Click **Try it out**
- Fill in:
```json
{
  "skill_name": "Python",
  "level": 4
}
```
- Click **Execute** — level must be between `1` (beginner) and `5` (expert).

#### Step 7 — List your skills
- Expand **GET /skills**
- Click **Try it out** → **Execute**
- Returns all skills you have added.

---

## 9. API Reference

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/` | No | Health check |
| POST | `/register` | No | Create a new user account |
| POST | `/login` | No | Login with JSON, returns JWT |
| POST | `/token` | No | Login with form data (Swagger Authorize button) |
| POST | `/profile` | Yes | Create your profile |
| GET | `/profile/me` | Yes | Get your profile |
| POST | `/skills` | Yes | Add a skill (level 1–5) |
| GET | `/skills` | Yes | List all your skills |

**Auth** = requires `Authorization: Bearer <token>` header.

---

## Project Structure

```
CREED/
├── .env                  # Environment variables (never commit this)
├── requirements.txt      # Python dependencies
└── app/
    ├── __init__.py
    ├── main.py           # App entry point, table creation
    ├── config.py         # Loads .env variables
    ├── db.py             # SQLAlchemy engine + session dependency
    ├── models.py         # Database table definitions
    ├── schemas.py        # Pydantic request/response shapes
    ├── auth.py           # Password hashing + JWT logic
    └── routes.py         # All API endpoints
```
