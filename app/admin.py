from flask import Blueprint, render_template

from .auth import admin_required
from .db import get_db

bp = Blueprint("admin", __name__, url_prefix="/admin")


@bp.route("/")
@admin_required
def panel():
    db = get_db()
    users = db.execute("SELECT id, username, role, locked_until FROM users ORDER BY id").fetchall()
    alerts = db.execute("SELECT * FROM security_alerts ORDER BY id DESC LIMIT 50").fetchall()
    return render_template("admin.html", users=users, alerts=alerts)
