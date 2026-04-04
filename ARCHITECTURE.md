# Architecture du Projet - TRS Digitalisation 🏭

Ce document présente l'architecture détaillée de l'application de gestion et de monitoring du TRS (Taux de Rendement Synthétique). L'application est consrtuite avec une architecture RESTful modulaire, respectant les principes SOLID, pour séparer clairement les responsabilités entre le Backend (Flask), la Base de données (PostgreSQL) et le Frontend (HTML/CSS/JS).

---

## 1. Architecture Globale

Le projet repose sur 3 couches principales :

1. **Frontend (Client-side)** : Interface utilisateur construite en HTML5 natif, CSS3 (Vanilla) et JavaScript. Elle consomme les API JSON exposées par le backend. Aucune logique métier complexe n'y réside (Thin Client).
2. **Backend (Server-side API)** : Développé en Python avec Flask. Il orchestre les accès à la base de données, la sécurité (authentification par session), et gère le routage métier via des *Blueprints*.
3. **Persistance (Database)** : Base de données PostgreSQL manipulée via l'ORM SQLAlchemy.

---

## 2. Structure Détaillée du Code (Principe SOLID)

Le code est divisé en modules spécialisés, ayant chacun une **responsabilité unique** :

```text
trs_digitalisation/
│
├── app.py                 # (Factory) Initialise l'application Flask, charge la configuration, lie les extensions et les Blueprints.
├── config.py              # Centralise les variables d'environnement et de configuration (clés secrètes, URI base de données).
├── extensions.py          # Initialise SQLAlchemy. Isolé pour éviter les dépendances circulaires entre `app.py` et les modèles.
├── models.py              # Définition des schémas de la base de données (Tables: Client, Usine, Machine, TrsHistory).
├── helpers.py             # Fonctions utilitaires (décorateurs d'authentification @require_login, logique de seeding demo).
│
├── routes/                # Dossier des contrôleurs (Blueprints)
│   ├── __init__.py        
│   ├── auth.py            # Logique d'authentification (Login, Register, Logout).
│   ├── pages.py           # Renvoie purement et simplement les templates HTML associés.
│   └── api.py             # API RESTful traitant les requêtes CRUD (JSON) du Frontend.
│
├── static/                # Fichiers statiques (Frontend pur)
│   ├── css/               # Stylesheets pour chaque page (base.css, dashboard.css, etc).
│   └── js/                # Logique frontend asynchrone (Appels Fetch API, rendu Chart.js).
│
└── templates/             # Vues (Jinja2) avec l'héritage standard depuis base.html.
```

---

## 3. Base de Données & Relations

L'architecture s'appuie sur une structure hiérarchique très relationnelle :

*   **Client (1) -> (N) Usine** : Un profil "Entreprise" peut posséder plusieurs sites géographiques (usines).
*   **Usine (1) -> (N) Machine** : Un site possède un parc de plusieurs machines avec une cadence théorique.
*   **Machine (1) -> (N) TrsHistory** : Chaque machine possède un historique temporel de performances, où des *snapshots* (photographies à l'instant T) des valeurs TRS, TDO, TP et TQ sont stockés avec un Timestamp (`recorded_at`).

---

## 4. API Endpoints (Architecture REST)

Le fichier `routes/api.py` expose les points de communication JSON utilisés par les fichiers JavaScript.

### Requêtes de récupération de données
*   `GET /api/dashboard-data` : Renvoie les KPI globaux, la liste de toutes les usines, et l'état de chaque machine (valeurs TRS) pour affichage en temps réel.
*   `GET /api/machines/<machine_id>/history` : Permet l'affichage des graphiques (Time-series) du TRS d'une machine précise sur *X* jours passés.
*   `GET /api/all-machines-history` : Récupère les données temporelles de toutes les machines pour comparaison.

### Gestion Administrative (CRUD)
*   `GET | POST /api/usines` : Récupère ou ajoute de nouvelles usines.
*   `PUT | DELETE /api/usines/<usine_id>` : Modification ou suppression en cascade d'une usine.
*   `POST /api/usines/<usine_id>/machines` : Rattache une nouvelle machine à une usine existante.
*   `PUT | DELETE /api/machines/<machine_id>` : Met à jour la configuration matérielle ou supprime une machine.

---

## 5. Comment basculer vers les Données Réelles (IoT Temps Réel)

Actuellement, l'application utilise une simulation (`seed_demo_history` dans `helpers.py`) qui injecte des données aléatoires à la création de la machine. L'objectif futur de ce projet est de capter des informations **réelles** sur le terrain.

Voici comment modifier l'architecture pour accueillir des automates (PLCs), capteurs IoT ou modules Node-RED :

### A. Créer un Endpoint d'Ingestion des Données (API Backend)
Dans le fichier `routes/api.py`, il va falloir créer et sécuriser une URL spécialement dédiée pour les machines afin de transmettre leurs capteurs en direct.

**Exemple de ce qu'il faudra ajouter :**
```python
@api_bp.route("/ingest/machine/<int:machine_id>", methods=["POST"])
# Attention: Remplacer @require_login par une vérification de Token Sécurisé API (ex: JWT)
def ingest_real_data(machine_id):
    machine = Machine.query.get_or_404(machine_id)
    data = request.get_json()
    
    # Récupération de données brutes envoyées par les capteurs via MQTT/Node-Red
    pieces_ok = data.get("pieces_ok", 0)
    pieces_rebus = data.get("pieces_rebus", 0)
    uptime_minutes = data.get("uptime", 0)
    
    # 1. Calculer les nouveaux KPI mathématiquement avec des règles industrielles réelles.
    # trs_calculé = f(uptime_minutes, pieces_ok, cadence_theorique)
    
    # 2. Insérer le snapshot dans TrsHistory
    new_record = TrsHistory(
        machine_id=machine.id,
        trs=trs_calculé, 
        tdo=tdo_calculé, ...
    )
    db.session.add(new_record)
    
    # 3. Mettre à jour l'entité machine courante
    machine.trs = round(trs_calculé, 1)
    db.session.commit()
    
    return jsonify({"status": "Data Ingested"}), 201
```

### B. Le Cycle d'Architecture Recommandé

Puisque les capteurs "Hall, Ultrasons, Encodeurs" ne parlent pas directement HTTP de manière fiable, je vous recommande la pile technologique suivante entre l'API et la Machine physique :

1. **Hardware** : ESP32 / Arduino / Automate s7-1200 relié aux capteurs.
2. **Protocole Métier** : Le HW envoie ses counts de pièces via **MQTT**.
3. **Middlware (Node-RED ou Script Python Edge)** : Écoute le topic MQTT de l'usine, agrège la donnée (ex: calcule "Pièces toutes les 5 mins"), et effectue une requête HTTP POST vers `VotreServeur.com/api/ingest/machine/1`.
4. **Base de Données** : Reçoit la donnée, stocke le log (`TrsHistory`).
5. **Dashboard Web** : 
   *(Modification Front-end possible)* : Modifiez le fichier `static/js/dashboard.js`. Actuellement, la fonction `loadDashboard()` est appelée *une seule fois* au chargement.  
   **Action :** Encapsulez-la dans un `setInterval(loadDashboard, 30000)` pour réactualiser le dashboard toutes les ~30 secondes et avoir une vue qui clignote / monte en "Temps Réel".

### C. Retrait des Données de Simulation
Le jour de la mise en production avec les vrais capteurs :
1. Allez dans `helpers.py`.
2. Videz ou supprimez la fonction `seed_demo_history`.
3. Allez dans `routes/auth.py` et `routes/api.py`, retirez la ligne `seed_demo_history(new_machine)` quand l'utilisateur ajoute une nouvelle machine. La machine démarrera alors formellement à TRS: `0.0`.
