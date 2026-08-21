# Deploying Halftone Studio so it's reachable from anywhere

This gets you a real public URL (e.g. `https://halftone-studio.onrender.com`) with HTTPS,
using Render's free tier. No server management, no credit card required for the free plan.

## Before you start: one important limitation

The free tier of most hosting platforms (Render included) uses an **ephemeral filesystem** —
it gets wiped and rebuilt on every deploy or occasional restart. Since this app uses SQLite
(a database stored in a file), that means **any projects or messages created after deploy will
be lost when the service restarts**, and it'll reset back to the seeded demo data.

This is fine for a demo/portfolio site where the seeded content is what you want people to
see. If you need data to actually persist (real client inquiries, real edits), you have two
options — both explained at the bottom of this file:
- Render's **persistent disks** (a small paid add-on, ~$1/mo for 1GB)
- Switch the database to a free hosted Postgres (e.g. Render's or Neon's free Postgres tier)

---

## Option A: Deploy to Render (recommended)

**1. Put the code on GitHub.**
Render deploys from a Git repository. If you don't already have the code on GitHub:
- Create a new repository at github.com (public or private, either works).
- Unzip the project you downloaded, then from inside the `halftone-studio` folder:
  ```bash
  git init
  git add .
  git commit -m "Initial commit"
  git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPO.git
  git push -u origin main
  ```

**2. Deploy on Render.**
- Go to [render.com](https://render.com) and sign up (free, GitHub login works).
- Click **New +** → **Blueprint**.
- Connect your GitHub account and select the repository you just pushed.
- Render will detect the `render.yaml` file in the repo root and configure everything
  automatically — service name, build command, start command, and a random `SECRET_KEY`.
- Click **Apply**. First deploy takes 2–5 minutes.

**3. Done.** Render gives you a URL like `https://halftone-studio.onrender.com` — that's
publicly reachable from anywhere, with free HTTPS. Sign in with the seeded admin account
(`admin@halftone.studio` / `StudioAdmin2026`) — **change this password** or create a new
admin and remove the demo one before sharing the link widely, since those default
credentials are printed in this very file.

**Note on the free tier:** Render's free web services "spin down" after 15 minutes of no
traffic and take ~30–60 seconds to wake back up on the next visit. That's normal for free
hosting, not a bug — upgrade to a paid instance ($7/mo) if you need it always-on.

---

## Option B: Deploy to PythonAnywhere (keeps SQLite data persistent, free)

If persistent data matters more than convenience, PythonAnywhere's free tier gives you a
real (non-ephemeral) filesystem, so your SQLite database survives restarts.

1. Sign up free at [pythonanywhere.com](https://www.pythonanywhere.com).
2. Open a **Bash console** from the dashboard and upload/clone your project into it.
3. Install dependencies: `pip install --user -r halftone-studio/backend/requirements.txt`
4. Run `python3 seed.py` once from inside `backend/`.
5. Go to the **Web** tab → **Add a new web app** → choose **Flask**, point it at
   `backend/app.py`, and set the working directory to `backend/`.
6. Reload the app. You'll get a URL like `yourusername.pythonanywhere.com`.

---

## If you outgrow SQLite: switching to a hosted Postgres

Both Render and Neon offer a free Postgres database. To switch:
1. Add `psycopg2-binary` to `requirements.txt`.
2. In `backend/db.py`, swap the `sqlite3.connect(...)` call for a Postgres connection using
   the `DATABASE_URL` your host provides (as an environment variable).
3. `schema.sql` needs minor syntax changes — SQLite's `INTEGER PRIMARY KEY AUTOINCREMENT`
   becomes Postgres's `SERIAL PRIMARY KEY`, and `datetime('now')` becomes `now()`.

This is a genuine code change, not a config flip — happy to do this conversion for you if
you decide you need it.
