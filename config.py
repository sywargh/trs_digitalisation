"""
Application configuration.
Single Responsibility: Only handles configuration values.
"""


class Config:
    SECRET_KEY = "trs_secret_key_2026"
    SQLALCHEMY_DATABASE_URI = "postgresql://postgres:atflmn89@localhost/trs_iot"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
