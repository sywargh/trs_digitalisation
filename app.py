"""
Application entry point.
Single Responsibility: Only creates the Flask app, registers blueprints,
and initialises the database. No business logic lives here.
"""

from flask import Flask

from config import Config
from extensions import db


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Initialise extensions
    db.init_app(app)

    # Register blueprints
    from routes.auth import auth_bp
    from routes.pages import pages_bp
    from routes.api import api_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(pages_bp)
    app.register_blueprint(api_bp)

    # Create tables
    with app.app_context():
        from models import Client, Usine, Machine, TrsHistory  # noqa: F401
        db.create_all()

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, port=5000)