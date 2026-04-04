"""
Page routes: dashboard, analysis, settings, profile.
Single Responsibility: Only renders HTML pages (no business logic).
"""

from flask import Blueprint, render_template

from helpers import require_login

pages_bp = Blueprint("pages", __name__)


@pages_bp.route("/dashboard")
@require_login
def dashboard(client):
    return render_template("dashboard.html", client=client, page="dashboard")


@pages_bp.route("/analysis")
@require_login
def analysis(client):
    return render_template("analysis.html", client=client, page="analysis")


@pages_bp.route("/settings")
@require_login
def settings(client):
    return render_template("settings.html", client=client, page="settings")


@pages_bp.route("/profile")
@require_login
def profile(client):
    return render_template("profile.html", client=client, page="profile")
