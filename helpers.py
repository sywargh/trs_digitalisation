"""
Shared helpers: authentication decorator and demo data seeder.
Single Responsibility: Utility functions used across multiple route modules.
"""

import random
from datetime import datetime, timedelta
from functools import wraps

from flask import redirect, session

from extensions import db
from models import Client, TrsHistory


def get_current_client():
    """Return the logged-in Client or None."""
    if "client_id" not in session:
        return None
    return db.session.get(Client, session["client_id"])


def require_login(f):
    """Decorator — redirects to /login if not authenticated."""
    @wraps(f)
    def decorated(*args, **kwargs):
        client = get_current_client()
        if not client:
            return redirect("/login")
        return f(client, *args, **kwargs)
    return decorated


def seed_demo_history(machine):
    """Generate 30 days of simulated TRS history for a machine."""
    now = datetime.utcnow()
    for i in range(30):
        day = now - timedelta(days=29 - i)
        base_trs = random.uniform(60, 95)
        base_tdo = random.uniform(75, 98)
        base_tp = random.uniform(65, 95)
        base_tq = random.uniform(85, 99)
        record = TrsHistory(
            machine_id=machine.id,
            trs=round(base_trs, 1),
            tdo=round(base_tdo, 1),
            tp=round(base_tp, 1),
            tq=round(base_tq, 1),
            recorded_at=day,
        )
        db.session.add(record)
    # Update machine current values with the latest
    machine.trs = round(base_trs, 1)
    machine.tdo = round(base_tdo, 1)
    machine.tp = round(base_tp, 1)
    machine.tq = round(base_tq, 1)
    machine.status = "online"
