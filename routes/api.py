"""
JSON API routes: CRUD for usines, machines, TRS history, profile.
Single Responsibility: Only handles API data endpoints.
Open/Closed: New resource endpoints can be added without modifying existing ones.
"""

from datetime import datetime, timedelta

from flask import Blueprint, jsonify, request

from extensions import db
from models import Usine, Machine, TrsHistory
from helpers import require_login, seed_demo_history
from config import Config

api_bp = Blueprint("api", __name__, url_prefix="/api")


# ── Dashboard Data ──────────────────────────────────────────

@api_bp.route("/dashboard-data")
@require_login
def dashboard_data(client):
    usines_data = []
    all_machines = []
    total_trs = []
    alerts = 0

    for u in client.usines:
        machines = []
        for m in u.machines:
            total_trs.append(m.trs)
            if m.trs < 70:
                alerts += 1
            machines.append({
                "id": m.id, "nom": m.nom, "status": m.status,
                "cadence_theorique": m.cadence_theorique,
                "trs": m.trs, "tdo": m.tdo, "tp": m.tp, "tq": m.tq,
                "seuil_vibration": m.seuil_vibration,
                "seuil_piece_cm": m.seuil_piece_cm,
                "delai_mesures": m.delai_mesures,
                "capteur_vitesse": m.capteur_vitesse,
                "capteur_pieces": m.capteur_pieces,
                "capteur_dispo": m.capteur_dispo,
                "capteur_qualite": m.capteur_qualite,
            })
            all_machines.append(machines[-1])
        usines_data.append({
            "id": u.id, "nom": u.nom, "ville": u.ville,
            "pays": u.pays, "tr": u.tr, "postes": u.postes,
            "machines": machines,
        })

    avg_trs = round(sum(total_trs) / len(total_trs), 1) if total_trs else 0

    return jsonify({
        "kpis": {
            "trs_moyen": avg_trs,
            "usines_count": len(client.usines),
            "machines_count": len(all_machines),
            "alerts": alerts,
        },
        "usines": usines_data,
        "machines": all_machines,
    })


# ── Usine CRUD ──────────────────────────────────────────────

@api_bp.route("/usines", methods=["GET"])
@require_login
def get_usines(client):
    result = []
    for u in client.usines:
        result.append({
            "id": u.id, "nom": u.nom, "ville": u.ville,
            "pays": u.pays, "tr": u.tr, "postes": u.postes,
            "machines_count": len(u.machines),
            "machines": [{
                "id": m.id, "nom": m.nom,
                "cadence_theorique": m.cadence_theorique,
                "trs": m.trs, "status": m.status,
                "seuil_vibration": m.seuil_vibration,
                "seuil_piece_cm": m.seuil_piece_cm,
                "delai_mesures": m.delai_mesures,
                "capteur_vitesse": m.capteur_vitesse,
                "capteur_pieces": m.capteur_pieces,
                "capteur_dispo": m.capteur_dispo,
                "capteur_qualite": m.capteur_qualite,
            } for m in u.machines],
        })
    return jsonify(result)


@api_bp.route("/usines", methods=["POST"])
@require_login
def add_usine(client):
    data = request.get_json()
    usine = Usine(
        client_id=client.id,
        nom=data.get("nom", "Nouvelle usine"),
        ville=data.get("ville", ""),
        pays=data.get("pays", "Tunisie"),
        tr=int(data.get("tr", 8)),
        postes=int(data.get("postes", 1)),
    )
    db.session.add(usine)
    db.session.commit()
    return jsonify({"status": "ok", "id": usine.id})


@api_bp.route("/usines/<int:usine_id>", methods=["PUT"])
@require_login
def update_usine(client, usine_id):
    usine = Usine.query.filter_by(id=usine_id, client_id=client.id).first()
    if not usine:
        return jsonify({"error": "Not found"}), 404
    data = request.get_json()
    usine.nom = data.get("nom", usine.nom)
    usine.ville = data.get("ville", usine.ville)
    usine.pays = data.get("pays", usine.pays)
    usine.tr = int(data.get("tr", usine.tr))
    usine.postes = int(data.get("postes", usine.postes))
    db.session.commit()
    return jsonify({"status": "ok"})


@api_bp.route("/usines/<int:usine_id>", methods=["DELETE"])
@require_login
def delete_usine(client, usine_id):
    usine = Usine.query.filter_by(id=usine_id, client_id=client.id).first()
    if not usine:
        return jsonify({"error": "Not found"}), 404
    db.session.delete(usine)
    db.session.commit()
    return jsonify({"status": "ok"})


# ── Machine CRUD ────────────────────────────────────────────

@api_bp.route("/usines/<int:usine_id>/machines", methods=["POST"])
@require_login
def add_machine(client, usine_id):
    usine = Usine.query.filter_by(id=usine_id, client_id=client.id).first()
    if not usine:
        return jsonify({"error": "Usine not found"}), 404
    data = request.get_json()
    machine = Machine(
        usine_id=usine.id,
        nom=data.get("nom", "Nouvelle machine"),
        cadence_theorique=float(data.get("cadence_theorique", 50)),
        status="offline",
        seuil_vibration=float(data.get("seuil_vibration", 0.0)),
        seuil_piece_cm=float(data.get("seuil_piece_cm", 0.0)),
        delai_mesures=int(data.get("delai_mesures", 60)),
        capteur_vitesse=data.get("capteur_vitesse", "simulation"),
        capteur_pieces=data.get("capteur_pieces", "simulation"),
        capteur_dispo=data.get("capteur_dispo", "simulation"),
        capteur_qualite=data.get("capteur_qualite", "simulation"),
    )
    db.session.add(machine)
    db.session.flush()
    seed_demo_history(machine)
    db.session.commit()
    return jsonify({"status": "ok", "id": machine.id})


@api_bp.route("/machines/<int:machine_id>", methods=["PUT"])
@require_login
def update_machine(client, machine_id):
    machine = Machine.query.join(Usine).filter(
        Machine.id == machine_id, Usine.client_id == client.id
    ).first()
    if not machine:
        return jsonify({"error": "Not found"}), 404
    data = request.get_json()
    machine.nom = data.get("nom", machine.nom)
    machine.cadence_theorique = float(data.get("cadence_theorique", machine.cadence_theorique))
    machine.seuil_vibration = float(data.get("seuil_vibration", machine.seuil_vibration))
    machine.seuil_piece_cm = float(data.get("seuil_piece_cm", machine.seuil_piece_cm))
    machine.delai_mesures = int(data.get("delai_mesures", machine.delai_mesures))
    machine.capteur_vitesse = data.get("capteur_vitesse", machine.capteur_vitesse)
    machine.capteur_pieces = data.get("capteur_pieces", machine.capteur_pieces)
    machine.capteur_dispo = data.get("capteur_dispo", machine.capteur_dispo)
    machine.capteur_qualite = data.get("capteur_qualite", machine.capteur_qualite)
    db.session.commit()
    return jsonify({"status": "ok"})


@api_bp.route("/machines/<int:machine_id>", methods=["DELETE"])
@require_login
def delete_machine(client, machine_id):
    machine = Machine.query.join(Usine).filter(
        Machine.id == machine_id, Usine.client_id == client.id
    ).first()
    if not machine:
        return jsonify({"error": "Not found"}), 404
    db.session.delete(machine)
    db.session.commit()
    return jsonify({"status": "ok"})


@api_bp.route("/machines/<int:machine_id>/details")
@require_login
def machine_details(client, machine_id):
    machine = Machine.query.join(Usine).filter(
        Machine.id == machine_id, Usine.client_id == client.id
    ).first()
    
    if not machine:
        return jsonify({"error": "Not found"}), 404
        
    # Hardcoded mock data for fields expected from Node-RED later
    import random
    mock_details = {
        "pieces_ok": random.randint(1000, 2500),
        "pieces_rebus": random.randint(5, 50),
        "cycle_time": round(60 / machine.cadence_theorique, 2) if machine.cadence_theorique > 0 else 0,
        "temperature": round(random.uniform(40.0, 75.0), 1),
        "vibration": round(random.uniform(0.5, 2.5), 2),
        "sensor_health": "Optimal" if machine.status == "online" else "Warning"
    }

    return jsonify({
        "id": machine.id,
        "nom": machine.nom,
        "usine_nom": machine.usine.nom,
        "status": machine.status,
        "cadence_theorique": machine.cadence_theorique,
        "trs": machine.trs,
        "tdo": machine.tdo,
        "tp": machine.tp,
        "tq": machine.tq,
        "capteur_vitesse": machine.capteur_vitesse,
        "capteur_pieces": machine.capteur_pieces,
        "capteur_dispo": machine.capteur_dispo,
        "capteur_qualite": machine.capteur_qualite,
        "mock_live_data": mock_details
    })

# ── TRS History ─────────────────────────────────────────────

@api_bp.route("/machines/<int:machine_id>/history")
@require_login
def machine_history(client, machine_id):
    machine = Machine.query.join(Usine).filter(
        Machine.id == machine_id, Usine.client_id == client.id
    ).first()
    if not machine:
        return jsonify({"error": "Not found"}), 404

    days = request.args.get("days", 30, type=int)
    since = datetime.utcnow() - timedelta(days=days)

    records = TrsHistory.query.filter(
        TrsHistory.machine_id == machine_id,
        TrsHistory.recorded_at >= since,
    ).order_by(TrsHistory.recorded_at).all()

    return jsonify({
        "machine_nom": machine.nom,
        "data": [{
            "date": r.recorded_at.strftime("%Y-%m-%d"),
            "trs": r.trs, "tdo": r.tdo, "tp": r.tp, "tq": r.tq,
        } for r in records],
    })


@api_bp.route("/all-machines-history")
@require_login
def all_machines_history(client):
    days = request.args.get("days", 30, type=int)
    since = datetime.utcnow() - timedelta(days=days)
    result = []
    for u in client.usines:
        for m in u.machines:
            records = TrsHistory.query.filter(
                TrsHistory.machine_id == m.id,
                TrsHistory.recorded_at >= since,
            ).order_by(TrsHistory.recorded_at).all()
            result.append({
                "machine_id": m.id,
                "machine_nom": m.nom,
                "usine_nom": u.nom,
                "data": [{
                    "date": r.recorded_at.strftime("%Y-%m-%d"),
                    "trs": r.trs, "tdo": r.tdo, "tp": r.tp, "tq": r.tq,
                } for r in records],
            })
    return jsonify(result)


# ── Profile ─────────────────────────────────────────────────

@api_bp.route("/profile", methods=["PUT"])
@require_login
def update_profile(client):
    data = request.get_json()
    client.prenom = data.get("prenom", client.prenom)
    client.nom = data.get("nom", client.nom)
    client.telephone = data.get("telephone", client.telephone)
    client.entreprise = data.get("entreprise", client.entreprise)
    client.secteur = data.get("secteur", client.secteur)
    if data.get("new_password"):
        if data.get("current_password") == client.password:
            client.password = data["new_password"]
        else:
            return jsonify({"error": "Mot de passe actuel incorrect"}), 400
    db.session.commit()
    return jsonify({"status": "ok"})


# ── IoT Ingestion (Node-RED / Raspberry Pi) ───────────────

@api_bp.route("/ingest/machine/<int:machine_id>", methods=["POST"])
def ingest_machine_data(machine_id):
    """
    Endpoint for Raspberry Pi / Node-RED to push real-time data.
    X-API-KEY header is required for security.
    """
    # 1. Security Check
    if request.headers.get("X-API-KEY") != Config.API_KEY:
        return jsonify({"error": "Unauthorized: Invalid API Key"}), 403

    # 2. Get Machine
    machine = db.session.get(Machine, machine_id)
    if not machine:
        return jsonify({"error": "Machine not found"}), 404

    # 3. Parse and Update Current State
    data = request.get_json()
    machine.trs = data.get("trs", machine.trs)
    machine.tdo = data.get("tdo", machine.tdo)
    machine.tp = data.get("tp", machine.tp)
    machine.tq = data.get("tq", machine.tq)
    machine.status = data.get("status", "online")

    # 4. Hourly Snapshot Logic
    # We only save a history record if the last one was more than 1 hour ago
    last_record = TrsHistory.query.filter_by(machine_id=machine.id).order_by(TrsHistory.recorded_at.desc()).first()
    now = datetime.utcnow()

    if not last_record or (now - last_record.recorded_at).total_seconds() >= 3600:
        new_history = TrsHistory(
            machine_id=machine.id,
            trs=machine.trs,
            tdo=machine.tdo,
            tp=machine.tp,
            tq=machine.tq,
            recorded_at=now
        )
        db.session.add(new_history)

    db.session.commit()
    return jsonify({"status": "ok"})


# ── Legacy ──────────────────────────────────────────────────

@api_bp.route("/trs", methods=["POST"])
def trs():
    data = request.get_json()
    return jsonify({"status": "OK", "received": data})
