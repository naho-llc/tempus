import os

import click
from dotenv import load_dotenv
from flask import Flask
from werkzeug.security import generate_password_hash

from . import admin, auth, db, tasks
from .validators import validate_credentials


def create_app(test_config=None):
    load_dotenv()
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=os.environ.get("SECRET_KEY", "dev-solo-para-local"),
        DATABASE=os.environ.get("DATABASE", "tempus.db"),
        MAX_FAILED_ATTEMPTS=int(os.environ.get("MAX_FAILED_ATTEMPTS", 3)),
        LOCK_MINUTES=int(os.environ.get("LOCK_MINUTES", 5)),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
    )
    if test_config:
        app.config.update(test_config)

    app.teardown_appcontext(db.close_db)
    app.register_blueprint(auth.bp)
    app.register_blueprint(tasks.bp)
    app.register_blueprint(admin.bp)

    @app.after_request
    def security_headers(resp):
        # Defensa en profundidad contra XSS (H2)
        resp.headers["Content-Security-Policy"] = (
            "default-src 'self'; style-src 'self' https://cdn.jsdelivr.net; "
            "script-src 'self'; img-src 'self' data:"
        )
        resp.headers["X-Content-Type-Options"] = "nosniff"
        resp.headers["X-Frame-Options"] = "DENY"
        return resp

    @app.cli.command("init-db")
    def init_db_cmd():
        db.init_db()
        click.echo("Base de datos inicializada.")

    @app.cli.command("create-admin")
    @click.argument("username")
    @click.argument("password")
    def create_admin(username, password):
        errors = validate_credentials(username, password)
        if errors:
            raise click.ClickException(" ".join(errors))
        db.init_db()
        d = db.get_db()
        d.execute(
            "INSERT INTO users (username, password_hash, role) VALUES (?, ?, 'admin')",
            (username, generate_password_hash(password)),
        )
        d.commit()
        click.echo(f"Administrador '{username}' creado.")

    with app.app_context():
        db.init_db()
    return app
