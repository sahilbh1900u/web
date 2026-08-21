import os

from flask import Flask, jsonify, send_from_directory

from config import Config
from db import init_db, register_db

FRONTEND_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "frontend")


def create_app():
    app = Flask(__name__, static_folder=None)
    app.config.from_object(Config)

    register_db(app)

    from routes.auth import bp as auth_bp
    from routes.projects import bp as projects_bp
    from routes.contact import bp as contact_bp
    from routes.admin import bp as admin_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(projects_bp)
    app.register_blueprint(contact_bp)
    app.register_blueprint(admin_bp)

    # --- Error handlers -----------------------------------------------
    @app.errorhandler(404)
    def not_found(e):
        if "/api/" in str(e) or app.url_map.bind("").test(""):
            pass
        return jsonify(error="Not found."), 404

    @app.errorhandler(500)
    def server_error(e):
        app.logger.exception(e)
        return jsonify(error="Something went wrong on our end. Please try again."), 500

    # --- Static frontend (same-origin, so no CORS is needed) ----------
    @app.get("/")
    def index():
        return send_from_directory(FRONTEND_DIR, "index.html")

    @app.get("/<path:path>")
    def static_proxy(path):
        full_path = os.path.join(FRONTEND_DIR, path)
        if os.path.isfile(full_path):
            return send_from_directory(FRONTEND_DIR, path)
        # Client-side routes (e.g. /project/some-slug) fall back to index.html
        return send_from_directory(FRONTEND_DIR, "index.html")

    return app


app = create_app()

if __name__ == "__main__":
    if not os.path.exists(app.config["DATABASE_PATH"]):
        init_db(app)
        print(f"Initialized database at {app.config['DATABASE_PATH']}")
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=app.config["DEBUG"])
