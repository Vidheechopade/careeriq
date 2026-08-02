"""
CareerIQ — AI Career Assistant Backend
Flask application factory with all route blueprints.
"""

import os
from flask import Flask
from flask_cors import CORS
from config import Config
from models import db
from database import init_db


def create_app():
    app = Flask(
        __name__,
        static_folder="../frontend/dist",
        static_url_path="/"
    )
    app.config.from_object(Config)

    # Enable CORS for React frontend
    CORS(app)

    # Init database
    db.init_app(app)

    # Create uploads directory
    os.makedirs(app.config.get("UPLOAD_FOLDER", "uploads"), exist_ok=True)

    # Register blueprints
    from routes.chat import chat_bp
    from routes.user import user_bp
    from routes.resume import resume_bp
    from routes.interview import interview_bp
    from routes.jobs import jobs_bp
    from routes.applications import applications_bp

    app.register_blueprint(chat_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(resume_bp)
    app.register_blueprint(interview_bp)
    app.register_blueprint(jobs_bp)
    app.register_blueprint(applications_bp)

    # Initialize database and seed data
    init_db(app)

    @app.route("/api/health", methods=["GET"])
    def health():
        return {"status": "ok", "name": "CareerIQ API"}, 200

    # Catch-all route to serve the React SPA
    @app.route("/", defaults={"path": ""})
    @app.route("/<path:path>")
    def catch_all(path):
        if path.startswith("api/"):
            return {"error": "Not Found"}, 404
        return app.send_static_file("index.html")

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, port=5001)
