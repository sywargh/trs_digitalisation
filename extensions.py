"""
Flask extensions (SQLAlchemy).
Separated to avoid circular imports between models and routes.
"""

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
