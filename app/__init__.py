"""Student Management System - Flask application factory."""
import os

from flask import Flask

from .models import db


def create_app(test_config=None):
    """Create and configure the Flask application."""
    app = Flask(__name__)

    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY", "dev-secret-key"),
        # PostgreSQL in Docker (set by docker-compose / Terraform),
        # SQLite file as a fallback for local development.
        SQLALCHEMY_DATABASE_URI=os.environ.get(
            "DATABASE_URL", "sqlite:///students.db"
        ),
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        APP_VERSION=os.environ.get("APP_VERSION", "1.0.0"),
    )

    if test_config:
        app.config.update(test_config)

    db.init_app(app)

    from .routes import bp
    app.register_blueprint(bp)

    with app.app_context():
        db.create_all()
        # Close the connections opened by create_all so that gunicorn
        # workers (forked after --preload) each open their own connections.
        # (Skipped for SQLite: an in-memory test database would be lost.)
        if db.engine.dialect.name != "sqlite":
            db.engine.dispose()

    @app.context_processor
    def inject_version():
        return {"app_version": app.config["APP_VERSION"]}

    return app
