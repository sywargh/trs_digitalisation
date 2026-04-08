"""
Authentication routes: login, register, logout.
Single Responsibility: Only handles auth-related endpoints.
"""

from flask import Blueprint, render_template, request, redirect, session

from extensions import db
from models import Client, Usine, Machine
from helpers import seed_demo_history

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/")
def index():
    return redirect("/login")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "").strip()
        client = Client.query.filter_by(email=email).first()
        if client and client.password == password:
            session["client_id"] = client.id
            return redirect("/dashboard")
        return render_template("login.html", error="Email ou mot de passe incorrect")
    return render_template("login.html")


@auth_bp.route("/register", methods=["POST"])
def register():
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "").strip()
    prenom = request.form.get("prenom", "")
    nom = request.form.get("nom", "")
    entreprise = request.form.get("entreprise", "")
    telephone = request.form.get("telephone", "")
    secteur = request.form.get("secteur", "")

    if Client.query.filter_by(email=email).first():
        return render_template("login.html", error="Cet email est déjà utilisé")

    new_client = Client(
        email=email, password=password, prenom=prenom, nom=nom,
        entreprise=entreprise, telephone=telephone, secteur=secteur,
    )
    db.session.add(new_client)
    db.session.flush()

    new_usine = Usine(
        client_id=new_client.id,
        nom=request.form.get("usine_nom", "Usine principale"),
        ville=request.form.get("usine_ville", ""),
        pays=request.form.get("usine_pays", "Tunisie"),
        tr=int(request.form.get("usine_tr", 8)),
        postes=int(request.form.get("usine_postes", 1)),
    )
    db.session.add(new_usine)
    db.session.flush()

    i = 0
    while request.form.get(f"machine_nom_{i}"):
        new_machine = Machine(
            usine_id=new_usine.id,
            nom=request.form.get(f"machine_nom_{i}"),
            cadence_theorique=float(request.form.get(f"machine_cadence_{i}", 50)),
            trs=0, tdo=0, tp=0, tq=0,
            status="offline",
            seuil_vibration=float(request.form.get(f"machine_seuil_vibration_{i}", 0.0)),
            seuil_piece_cm=float(request.form.get(f"machine_seuil_piece_cm_{i}", 0.0)),
            delai_mesures=int(request.form.get(f"machine_delai_{i}", 60)),
            capteur_vitesse=request.form.get(f"machine_capteur_vitesse_{i}", "simulation"),
            capteur_pieces=request.form.get(f"machine_capteur_pieces_{i}", "simulation"),
            capteur_dispo=request.form.get(f"machine_capteur_dispo_{i}", "simulation"),
            capteur_qualite=request.form.get(f"machine_capteur_qualite_{i}", "simulation"),
        )
        db.session.add(new_machine)
        db.session.flush()
        seed_demo_history(new_machine)
        i += 1

    db.session.commit()
    session["client_id"] = new_client.id
    return redirect("/dashboard")


@auth_bp.route("/logout")
def logout():
    session.clear()
    return redirect("/login")
