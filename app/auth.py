import functools
from datetime import datetime, timedelta

from flask import (Blueprint, current_app, flash, g, redirect, render_template,
                   request, session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash

from .alerts import notify_failed_logins
from .db import get_db
from .validators import validate_credentials, validate_telegram_chat_id

bp = Blueprint("auth", __name__)
FMT = "%Y-%m-%d %H:%M:%S"


@bp.before_app_request
def load_user():
    uid = session.get("user_id")
    g.user = None
    if uid is not None:
        g.user = get_db().execute(
            "SELECT id, username, role FROM users WHERE id = ?", (uid,)
        ).fetchone()


def login_required(view):
    @functools.wraps(view)
    def wrapped(**kwargs):
        if g.user is None:
            return redirect(url_for("auth.login"))
        return view(**kwargs)
    return wrapped


def admin_required(view):
    """RS6: el rol se verifica en el servidor en cada ruta de administracion."""
    @functools.wraps(view)
    def wrapped(**kwargs):
        if g.user is None:
            return redirect(url_for("auth.login"))
        if g.user["role"] != "admin":
            return render_template("error.html", msg="Acceso denegado."), 403
        return view(**kwargs)
    return wrapped


@bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        chat_id = request.form.get("telegram_chat_id", "").strip()
        errors = validate_credentials(username, password) + validate_telegram_chat_id(chat_id)
        if not errors:
            db = get_db()
            if db.execute("SELECT 1 FROM users WHERE username = ?", (username,)).fetchone():
                errors.append("Ese usuario ya existe.")
            else:
                db.execute(
                    "INSERT INTO users (username, password_hash, telegram_chat_id) VALUES (?, ?, ?)",
                    (username, generate_password_hash(password), chat_id or None),  # RS1
                )
                db.commit()
                flash("Cuenta creada. Inicia sesion.")
                return redirect(url_for("auth.login"))
        for e in errors:
            flash(e)
    return render_template("register.html")


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        db = get_db()
        user = db.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        now = datetime.utcnow()
        generic = "Usuario o contrasena incorrectos."

        if user and user["locked_until"] and datetime.strptime(user["locked_until"], FMT) > now:
            flash("Cuenta bloqueada temporalmente. Intenta mas tarde.")  # RS7
        elif user and check_password_hash(user["password_hash"], password):
            db.execute("UPDATE users SET failed_attempts = 0, locked_until = NULL WHERE id = ?", (user["id"],))
            db.commit()
            session.clear()
            session["user_id"] = user["id"]
            return redirect(url_for("tasks.index"))
        else:
            if user:
                attempts = user["failed_attempts"] + 1
                limit = current_app.config["MAX_FAILED_ATTEMPTS"]
                if attempts >= limit:
                    minutes = current_app.config["LOCK_MINUTES"]
                    until = (now + timedelta(minutes=minutes)).strftime(FMT)
                    db.execute("UPDATE users SET failed_attempts = 0, locked_until = ? WHERE id = ?", (until, user["id"]))
                    db.commit()
                    notify_failed_logins(user["username"], user["telegram_chat_id"], attempts, minutes)  # RF6
                else:
                    db.execute("UPDATE users SET failed_attempts = ? WHERE id = ?", (attempts, user["id"]))
                    db.commit()
            flash(generic)
    return render_template("login.html")


@bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("auth.login"))
