from flask import Flask, render_template, request, redirect, session, jsonify

app = Flask(__name__)
app.secret_key = "trs_secret_key_2026"

# ── Base de données simulée (sera remplacée par PostgreSQL) ──
CLIENTS = {
    "client@trs.com": {
        "password": "admin123",
        "prenom": "Ahmed",
        "nom": "Ben Ali",
        "entreprise": "Entreprise Alpha",
        "telephone": "+216 20 000 000",
        "secteur": "Mécanique",
        "usines": [
            {
                "id": 1, "nom": "Usine Tunis", "ville": "Tunis", "pays": "Tunisie",
                "tr": 8, "postes": 2,
                "machines": [
                    {"id": 1, "nom": "Machine 1", "cadence_theorique": 50,
                     "trs": 79, "tdo": 92.6, "tp": 78.3, "tq": 96.8, "status": "online",
                     "capteur_vitesse": "hall", "capteur_pieces": "ultrason",
                     "capteur_dispo": "adxl345", "capteur_qualite": "camera"},
                    {"id": 2, "nom": "Machine 2", "cadence_theorique": 50,
                     "trs": 65, "tdo": 87.4, "tp": 71.4, "tq": 91.8, "status": "online",
                     "capteur_vitesse": "hall", "capteur_pieces": "ultrason",
                     "capteur_dispo": "adxl345", "capteur_qualite": "simulation"},
                    {"id": 3, "nom": "Machine 3", "cadence_theorique": 45,
                     "trs": 88, "tdo": 95.1, "tp": 89.2, "tq": 97.5, "status": "online",
                     "capteur_vitesse": "encodeur", "capteur_pieces": "camera",
                     "capteur_dispo": "adxl345", "capteur_qualite": "camera"},
                ]
            },
            {
                "id": 2, "nom": "Usine Sfax", "ville": "Sfax", "pays": "Tunisie",
                "tr": 8, "postes": 1,
                "machines": [
                    {"id": 4, "nom": "Machine 1", "cadence_theorique": 40,
                     "trs": 55, "tdo": 80.0, "tp": 65.0, "tq": 90.0, "status": "offline",
                     "capteur_vitesse": "simulation", "capteur_pieces": "simulation",
                     "capteur_dispo": "simulation", "capteur_qualite": "simulation"},
                    {"id": 5, "nom": "Machine 2", "cadence_theorique": 60,
                     "trs": 91, "tdo": 96.0, "tp": 92.0, "tq": 98.0, "status": "online",
                     "capteur_vitesse": "hall", "capteur_pieces": "ultrason",
                     "capteur_dispo": "adxl345", "capteur_qualite": "camera"},
                ]
            }
        ]
    },
    "demo@trs.com": {
        "password": "demo123",
        "prenom": "Sara",
        "nom": "Mansouri",
        "entreprise": "Entreprise Beta",
        "telephone": "+216 25 000 000",
        "secteur": "Textile",
        "usines": [
            {
                "id": 3, "nom": "Usine Sousse", "ville": "Sousse", "pays": "Tunisie",
                "tr": 8, "postes": 1,
                "machines": [
                    {"id": 6, "nom": "Machine 1", "cadence_theorique": 35,
                     "trs": 82, "tdo": 91.0, "tp": 85.0, "tq": 97.0, "status": "online",
                     "capteur_vitesse": "hall", "capteur_pieces": "ultrason",
                     "capteur_dispo": "adxl345", "capteur_qualite": "camera"},
                ]
            }
        ]
    }
}

def get_client():
    if "client" not in session:
        return None
    return CLIENTS.get(session["client"])

# ── Routes ──────────────────────────────────────────────────

@app.route("/")
def index():
    return redirect("/login")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "").strip()
        if email in CLIENTS and CLIENTS[email]["password"] == password:
            session["client"] = email
            return redirect("/dashboard")
        return render_template("login.html", error="Email ou mot de passe incorrect")
    return render_template("login.html")

@app.route("/register", methods=["POST"])
def register():
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "").strip()
    prenom = request.form.get("prenom", "")
    nom = request.form.get("nom", "")
    entreprise = request.form.get("entreprise", "")
    telephone = request.form.get("telephone", "")
    secteur = request.form.get("secteur", "")

    # Vérifier si email existe déjà
    if email in CLIENTS:
        return render_template("login.html", error="Cet email est déjà utilisé")

    # Construire les machines
    machines = []
    machine_id = 100
    i = 0
    while request.form.get(f"machine_nom_{i}"):
        machines.append({
            "id": machine_id + i,
            "nom": request.form.get(f"machine_nom_{i}"),
            "cadence_theorique": float(request.form.get(f"machine_cadence_{i}", 50)),
            "trs": 0, "tdo": 0, "tp": 0, "tq": 0,
            "status": "offline",
            "capteur_vitesse": request.form.get(f"machine_capteur_vitesse_{i}", "simulation"),
            "capteur_pieces": request.form.get(f"machine_capteur_pieces_{i}", "simulation"),
            "capteur_dispo": request.form.get(f"machine_capteur_dispo_{i}", "simulation"),
            "capteur_qualite": request.form.get(f"machine_capteur_qualite_{i}", "simulation"),
        })
        i += 1

    # Créer le nouveau client
    CLIENTS[email] = {
        "password": password,
        "prenom": prenom,
        "nom": nom,
        "entreprise": entreprise,
        "telephone": telephone,
        "secteur": secteur,
        "usines": [
            {
                "id": len(CLIENTS) + 10,
                "nom": request.form.get("usine_nom", "Usine principale"),
                "ville": request.form.get("usine_ville", ""),
                "pays": request.form.get("usine_pays", "Tunisie"),
                "tr": int(request.form.get("usine_tr", 8)),
                "postes": int(request.form.get("usine_postes", 1)),
                "machines": machines
            }
        ]
    }

    # Connecter directement après inscription
    session["client"] = email
    return redirect("/dashboard")

@app.route("/dashboard")
def dashboard():
    client = get_client()
    if not client:
        return redirect("/login")
    return render_template("dashboard.html", client=client)

@app.route("/usine/<int:usine_id>")
def usine(usine_id):
    client = get_client()
    if not client:
        return redirect("/login")
    usine_data = next((u for u in client["usines"] if u["id"] == usine_id), None)
    if not usine_data:
        return redirect("/dashboard")
    return render_template("usine.html", client=client, usine=usine_data)

@app.route("/machine/<int:machine_id>")
def machine(machine_id):
    client = get_client()
    if not client:
        return redirect("/login")
    for u in client["usines"]:
        for m in u["machines"]:
            if m["id"] == machine_id:
                return render_template("machine.html", client=client, machine=m, usine=u)
    return redirect("/dashboard")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

@app.route("/api/trs", methods=["POST"])
def api_trs():
    data = request.get_json()
    return jsonify({"status": "OK", "received": data})

if __name__ == "__main__":
    app.run(debug=True, port=5000)