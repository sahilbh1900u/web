# Halftone Studio

A complete, working full-stack website inspired by [activetheory.net](https://activetheory.net) —
a small design & engineering studio site with a public work archive, case-study pages, a
contact form, user accounts, and an admin dashboard for managing content. Built as a real,
runnable application: every button, form, and page is wired to a real backend and database,
not mocked.

This isn't a literal clone. It borrows activetheory.net's bold, dark, motion-first sensibility
and reinterprets it as an original studio ("Halftone") with its own identity, copy, and a
signature generative dot-grid visual system used for the hero background and every case
study's cover art.

---

## Why this stack (read this first)

The brief suggested React/Next.js + Node + PostgreSQL. This build uses **vanilla HTML/CSS/JS
+ Flask + SQLite** instead. That's a deliberate substitution, not a shortcut:

- It was built and tested in a sandboxed environment with **no network access**, so nothing
  requiring `npm install` or a Postgres server could actually be installed or run there.
- Flask, SQLite, and vanilla JS are pre-installed / dependency-free, which meant the whole
  stack could be built **and genuinely tested end-to-end** — every API endpoint was hit with
  curl, and the UI was driven with a real headless browser (register → login → create a
  project via the admin form → confirm it appears on the public site → submit a contact form
  → mark it read). Three real bugs were caught and fixed this way.
- The architecture translates directly if you'd rather run Node/Express/Postgres: the API
  contract (routes, payloads, status codes) and the frontend (plain fetch calls, no
  framework-specific code) don't care what's behind `/api`. Swapping the backend wouldn't
  require touching the frontend.

If you specifically need Next.js/Postgres, this repo is still a complete, working reference
for the schema, API surface, and UI — porting the backend is mechanical (the `routes/` files
map almost 1:1 to REST handlers, and `schema.sql` maps almost 1:1 to a Prisma schema).

---

## Tech stack

**Frontend:** Plain HTML/CSS/JavaScript. No build step, no framework, no bundler — open the
files or serve them and they work. Fetches JSON from the API with the native `fetch` API.

**Backend:** Python 3 + Flask, organized as blueprints (`auth`, `projects`, `contact`, `admin`).

**Database:** SQLite (file-based, zero setup). Swappable for Postgres/MySQL by changing the
connection in `backend/db.py` — the SQL in `schema.sql` and the route handlers use portable
syntax and would need only minor adjustment (SQLite's `AUTOINCREMENT` → Postgres `SERIAL`,
etc).

**Auth:** JWT stored in an `httpOnly`, `SameSite=Lax` cookie. Passwords hashed with Werkzeug's
PBKDF2 implementation (`generate_password_hash` / `check_password_hash`).

---

## Project structure

```
halftone-studio/
├── backend/
│   ├── app.py               # Flask app factory, blueprint registration, static serving
│   ├── config.py             # All configuration, read from environment variables
│   ├── db.py                  # SQLite connection helper (request-scoped)
│   ├── schema.sql             # Full DB schema: tables, constraints, indexes
│   ├── seed.py                 # Creates schema + demo admin + 8 example case studies
│   ├── requirements.txt
│   ├── .env.example
│   ├── routes/
│   │   ├── auth.py            # register / login / logout / me
│   │   ├── projects.py        # public: list (search/filter/paginate), detail
│   │   ├── contact.py         # public: contact form submission
│   │   └── admin.py           # admin-only: project CRUD, message inbox, stats
│   └── utils/
│       └── auth_utils.py       # JWT issue/verify, decorators, validation, rate limiting
├── frontend/
│   ├── index.html               # Home: hero, featured work, about, contact form
│   ├── work.html                 # Full archive: search, category filter, pagination
│   ├── project.html               # Case study detail (reads ?slug=)
│   ├── login.html / register.html
│   ├── admin/dashboard.html        # Admin: stats, project CRUD, message inbox
│   ├── css/style.css                # Full design system (tokens, components, states)
│   ├── js/api.js                     # Fetch wrapper / API client
│   ├── js/main.js                     # Shared UI: nav, toasts, reveal animation, canvas art
│   ├── js/admin.js                     # Admin dashboard logic
│   ├── robots.txt
│   └── sitemap.xml
└── .gitignore
```

---

## Database schema

**users** — `id, name, email (unique), password_hash, role ('user'|'admin'), created_at`

**projects** — `id, slug (unique), title, client, category, year, summary, description, tags,
palette, featured, created_by → users.id, created_at, updated_at`
Indexed on `category`, `featured`, `year`. `category` is constrained to one of
`Web Experience | Motion | Brand | Installation`.

**contact_messages** — `id, name, email, budget, message, is_read, created_at`
Indexed on `created_at`.

Full DDL is in `backend/schema.sql`.

---

## API reference

All endpoints are under `/api`. Auth uses an `httpOnly` cookie — no bearer tokens to manage
manually; the browser sends it automatically on same-origin requests.

| Method | Path | Auth | Description |
|---|---|---|---|
| POST | `/api/auth/register` | — | Create an account. Rate-limited: 5/min/IP. |
| POST | `/api/auth/login` | — | Sign in. Rate-limited: 8/min/IP. |
| POST | `/api/auth/logout` | — | Clear session cookie. |
| GET | `/api/auth/me` | — | Current user, or `{user: null}`. |
| GET | `/api/projects` | — | List. Query: `search`, `category`, `page`, `per_page`. |
| GET | `/api/projects/<slug>` | — | Single project detail. |
| POST | `/api/contact` | — | Submit inquiry. Rate-limited: 5/min/IP. |
| GET | `/api/admin/stats` | admin | Dashboard counts. |
| POST | `/api/admin/projects` | admin | Create a project. |
| PUT | `/api/admin/projects/<id>` | admin | Update a project (partial). |
| DELETE | `/api/admin/projects/<id>` | admin | Delete a project. |
| GET | `/api/admin/messages` | admin | Paginated inbox. |
| PUT | `/api/admin/messages/<id>/read` | admin | Mark a message read. |

Errors return `{"error": "human-readable message"}` with an appropriate status code
(400 validation, 401 unauthenticated, 403 unauthorized, 404 not found, 409 conflict,
429 rate-limited, 500 server error). Validation errors on forms also return a `fields`
object keyed by field name, which the frontend uses to show inline errors.

---

## Setup & running locally

**Requirements:** Python 3.10+.

```bash
cd halftone-studio/backend

# 1. Install dependencies
pip install -r requirements.txt

# 2. Configure environment
cp .env.example .env
# Edit .env — at minimum, set a real SECRET_KEY for anything beyond local testing.

# 3. Create the database and seed demo content
python3 seed.py
# This creates backend/instance/halftone.db, an admin account, and 8 example case studies.
# Prints the demo admin credentials — override them via SEED_ADMIN_EMAIL /
# SEED_ADMIN_PASSWORD in .env before seeding if you don't want the default ones.

# 4. Run the app (serves both the API and the frontend on the same origin)
python3 app.py
```

Visit **http://localhost:5000** — that's the whole app, frontend and backend on one server,
so there's no CORS configuration to worry about. Sign in at `/login.html` with the seeded
admin account to reach `/admin/dashboard.html`.

To reset the database, delete `backend/instance/halftone.db` and re-run `python3 seed.py`.

### Running the frontend separately (optional)

Because the frontend is plain static files, you can also serve it independently (e.g. from
Nginx or any static host) — just point `API_BASE` in `frontend/js/api.js` at your backend's
URL, and add CORS handling in Flask (`flask-cors`, not included here since the default setup
serves both from one origin).

---

## Environment variables

All in `backend/.env` (see `.env.example`):

| Variable | Purpose | Default |
|---|---|---|
| `SECRET_KEY` | Signs auth tokens. **Change this in production.** | dev key (insecure) |
| `FLASK_ENV` | `development` or `production` | `development` |
| `COOKIE_SECURE` | Set `true` once served over HTTPS | `false` |
| `DATABASE_PATH` | SQLite file location | `instance/halftone.db` |
| `SEED_ADMIN_EMAIL` / `SEED_ADMIN_PASSWORD` | Demo admin credentials used by `seed.py` | see `.env.example` |
| `PORT` | Server port | `5000` |

Nothing sensitive is hardcoded in the source — everything above is read from the environment.

---

## Security notes

- Passwords are hashed with PBKDF2 (Werkzeug), never stored or logged in plaintext.
- Auth tokens are JWTs in `httpOnly` cookies — inaccessible to JavaScript, mitigating XSS
  token theft. `SameSite=Lax` mitigates CSRF for the common case; a dedicated CSRF token
  would be the next hardening step for a real deployment with cross-site form posts.
- All SQL uses parameterized queries — no string-built SQL anywhere, so no injection surface.
- Role checks (`admin_required`) are enforced server-side on every admin route; the frontend
  hiding admin UI is a convenience, not the security boundary.
- A simple in-memory rate limiter throttles login, registration, and contact submissions per
  IP. It's process-local (fine for one dev/demo instance) — swap for Redis-backed limiting
  (e.g. `flask-limiter` + Redis) behind a real load balancer with multiple workers.
- `SECRET_KEY` ships with an insecure default and **must** be overridden via environment
  variable before any real deployment.

---

## What's deliberately out of scope

Being upfront about the edges of this build:

- **No automated test suite.** The app was verified with manual + Playwright-driven testing
  during development (documented in the conversation this was built in), not a checked-in
  `pytest`/CI setup. Adding one would be the natural next step.
- **No file uploads** (e.g. real project images) — cover art is generated client-side from a
  small deterministic algorithm seeded by each project's slug, so there's no image storage or
  CDN to configure. Swapping in real uploaded images would mean adding an `image_url` column
  and a small upload endpoint.
- **No email sending** — contact form submissions are stored in the database and surfaced in
  the admin inbox, but no transactional email (e.g. via SendGrid/Postmark) is wired up.
- **No password reset flow.**
- **Rate limiting is in-memory**, not distributed — fine for one instance, not for a
  multi-process production deployment without changes noted above.

---

## Production deployment (sketch)

This ships with `gunicorn` in `requirements.txt` as a production WSGI server (Flask's own
dev server, used by `python3 app.py`, warns against production use).

```bash
cd backend
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

Beyond that: put it behind Nginx or another reverse proxy for TLS termination, set
`COOKIE_SECURE=true` and a strong random `SECRET_KEY` once HTTPS is in place, and consider
moving from SQLite to Postgres if you expect concurrent write load (SQLite handles concurrent
reads fine but serializes writes, which is a real limit under multi-worker gunicorn — the
schema was written to be portable to Postgres with minimal changes).

---

## Assumptions made

- activetheory.net's actual page structure wasn't scraped or copied — this recreates the
  *category* of site (creative studio, dark theme, bold type, motion, project showcase) with
  original design decisions, not its literal layout or content.
- "Users" here means both potential clients who create accounts to track inquiries, and studio
  admins who manage content — there's no distinct "client portal" feature (e.g. viewing your
  own past submissions), since the brief's auth requirements didn't specify one beyond
  register/login/roles.
- The seeded example case studies (Undertow, Grid Theory, etc.) are fictional, written for
  this project — not real Halftone Studio work, because Halftone Studio doesn't exist outside
  this build.
