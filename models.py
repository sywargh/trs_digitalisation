"""
Database models.
Single Responsibility: Each model class represents one database table.
"""

from datetime import datetime
from extensions import db


class Client(db.Model):
    """User account — represents a factory owner."""
    __tablename__ = "clients"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    prenom = db.Column(db.String(100))
    nom = db.Column(db.String(100))
    entreprise = db.Column(db.String(200))
    telephone = db.Column(db.String(20))
    secteur = db.Column(db.String(100))

    usines = db.relationship(
        "Usine", backref="client", lazy=True, cascade="all, delete-orphan"
    )


class Usine(db.Model):
    """Factory / production site."""
    __tablename__ = "usines"

    id = db.Column(db.Integer, primary_key=True)
    client_id = db.Column(db.Integer, db.ForeignKey("clients.id"), nullable=False)
    nom = db.Column(db.String(200), nullable=False)
    ville = db.Column(db.String(100))
    pays = db.Column(db.String(100))
    tr = db.Column(db.Integer, default=8)
    postes = db.Column(db.Integer, default=1)

    machines = db.relationship(
        "Machine", backref="usine", lazy=True, cascade="all, delete-orphan"
    )


class Machine(db.Model):
    """Individual machine inside a factory."""
    __tablename__ = "machines"

    id = db.Column(db.Integer, primary_key=True)
    usine_id = db.Column(db.Integer, db.ForeignKey("usines.id"), nullable=False)
    nom = db.Column(db.String(200), nullable=False)
    cadence_theorique = db.Column(db.Float, nullable=False)
    trs = db.Column(db.Float, default=0.0)
    tdo = db.Column(db.Float, default=0.0)
    tp = db.Column(db.Float, default=0.0)
    tq = db.Column(db.Float, default=0.0)
    status = db.Column(db.String(20), default="offline")
    
    # New configurations
    seuil_vibration = db.Column(db.Float, default=0.0)
    seuil_piece_cm = db.Column(db.Float, default=0.0)
    delai_mesures = db.Column(db.Integer, default=60) # In seconds
    
    capteur_vitesse = db.Column(db.String(50))
    capteur_pieces = db.Column(db.String(50))
    capteur_dispo = db.Column(db.String(50))
    capteur_qualite = db.Column(db.String(50))

    history = db.relationship(
        "TrsHistory", backref="machine", lazy=True, cascade="all, delete-orphan"
    )


class TrsHistory(db.Model):
    """Time-series record of TRS/TDO/TP/TQ for a machine."""
    __tablename__ = "trs_history"

    id = db.Column(db.Integer, primary_key=True)
    machine_id = db.Column(db.Integer, db.ForeignKey("machines.id"), nullable=False)
    trs = db.Column(db.Float, default=0.0)
    tdo = db.Column(db.Float, default=0.0)
    tp = db.Column(db.Float, default=0.0)
    tq = db.Column(db.Float, default=0.0)
    recorded_at = db.Column(db.DateTime, default=datetime.utcnow)
