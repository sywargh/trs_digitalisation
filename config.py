"""
Application configuration.
Single Responsibility: Only handles configuration values.
"""

import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "fallback_secret_if_not_found")
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL")
    API_KEY = os.environ.get("API_KEY")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
