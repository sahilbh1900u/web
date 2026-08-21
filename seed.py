"""
Run once to set up the database with the schema, a demo admin account,
and a set of example case studies:

    python3 seed.py
"""
import os
from werkzeug.security import generate_password_hash

from app import create_app
from db import init_db, get_db

ADMIN_EMAIL = os.environ.get("SEED_ADMIN_EMAIL", "admin@halftone.studio")
ADMIN_PASSWORD = os.environ.get("SEED_ADMIN_PASSWORD", "StudioAdmin2026")

PROJECTS = [
    dict(title="Undertow", client="Fathom Records", category="Web Experience", year=2026,
         summary="A scroll-driven audio-reactive site for a concept album about deep-sea pressure.",
         description="We built a WebGL-free, canvas-based visualizer that reads the album's stems in "
                      "real time and reshapes the page's typography and gradients around the current "
                      "track. The whole experience runs at 60fps on a five-year-old phone.",
         tags="audio,canvas,music,performance", palette="4D5DFF,10131A", featured=1),
    dict(title="Grid Theory", client="Meridian Transit", category="Brand", year=2026,
         summary="A wayfinding system and identity built entirely from a single 8px grid unit.",
         description="Every sign, ticket, map, and app screen in the system derives from one grid "
                      "constant, so the identity scales from a bus stop decal to a station facade "
                      "without ever needing a special case.",
         tags="identity,systems,transit", palette="FF6B4A,10131A", featured=1),
    dict(title="Loam", client="Terra Botanical Gardens", category="Installation", year=2025,
         summary="A pressure-sensitive floor installation that grows a digital garden as visitors walk.",
         description="256 embedded sensors track footfall across the gallery floor. Each step seeds a "
                      "procedural plant on the overhead projection, and the garden's density becomes a "
                      "living record of how many people visited that day.",
         tags="installation,generative,sensors", palette="6BFF9E,10131A", featured=1),
    dict(title="Fault Lines", client="Cartograph News", category="Web Experience", year=2025,
         summary="An interactive explainer turning ten years of seismic data into a scroll narrative.",
         description="Seismic readings for the Pacific rim are streamed into a WebGL globe that "
                      "responds to scroll position, letting readers feel the scale of a decade of "
                      "activity instead of just reading a table of numbers.",
         tags="dataviz,journalism,webgl", palette="4D5DFF,FF6B4A", featured=0),
    dict(title="Afterimage", client="Kessler Studio", category="Motion", year=2025,
         summary="A title sequence for a documentary about analog film preservation.",
         description="Hand-scanned film grain was procedurally recombined with generative typography "
                      "so that no two festival screenings of the sequence look quite the same.",
         tags="motion,film,typography", palette="F2F1ED,10131A", featured=0),
    dict(title="Common Ground", client="Assembly Civic Fund", category="Web Experience", year=2024,
         summary="A participatory budgeting tool that lets residents allocate a city's discretionary funds.",
         description="Residents distribute a fixed budget across proposals using a tactile slider "
                      "interface, then see in real time how their choices compare with their "
                      "neighborhood's. Turnout on the pilot district tripled the prior paper process.",
         tags="civic,dataviz,accessibility", palette="FF6B4A,10131A", featured=0),
    dict(title="Halftone Signal", client="Studio Self-Initiated", category="Motion", year=2024,
         summary="An open-source shader library for print-style halftone effects in the browser.",
         description="A small, dependency-free WebGL library that reproduces offset-print halftone "
                      "dot patterns in real time, released for other studios to build on.",
         tags="oss,shaders,tools", palette="4D5DFF,6BFF9E", featured=0),
    dict(title="Nine Lives", client="Basalt Games", category="Brand", year=2024,
         summary="A shape-shifting logo system for an indie studio's roguelike anthology.",
         description="The mark is defined as a set of rules rather than a fixed shape, so it "
                      "regenerates a new valid variation for every game the studio ships.",
         tags="identity,games,generative", palette="F2F1ED,10131A", featured=0),
]


def run():
    app = create_app()
    init_db(app)
    with app.app_context():
        db = get_db()

        admin = db.execute("SELECT id FROM users WHERE email = ?", (ADMIN_EMAIL,)).fetchone()
        if not admin:
            db.execute(
                "INSERT INTO users (name, email, password_hash, role) VALUES (?, ?, ?, 'admin')",
                ("Studio Admin", ADMIN_EMAIL, generate_password_hash(ADMIN_PASSWORD)),
            )
            print(f"Created admin user: {ADMIN_EMAIL} / {ADMIN_PASSWORD}")
        else:
            print("Admin user already exists, skipping.")

        admin_row = db.execute("SELECT id FROM users WHERE email = ?", (ADMIN_EMAIL,)).fetchone()

        existing = db.execute("SELECT COUNT(*) c FROM projects").fetchone()["c"]
        if existing == 0:
            import re
            for p in PROJECTS:
                slug = re.sub(r"[^a-z0-9]+", "-", p["title"].lower()).strip("-")
                db.execute(
                    """INSERT INTO projects (slug, title, client, category, year, summary, description,
                       tags, palette, featured, created_by) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (slug, p["title"], p["client"], p["category"], p["year"], p["summary"],
                     p["description"], p["tags"], p["palette"], p["featured"], admin_row["id"]),
                )
            print(f"Seeded {len(PROJECTS)} projects.")
        else:
            print("Projects already exist, skipping.")

        db.commit()


if __name__ == "__main__":
    run()
