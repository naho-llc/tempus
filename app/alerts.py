"""Alertas por Telegram ante intentos fallidos de inicio de sesion (RF6, RS8)."""
import os

import requests

from .db import get_db


def _send(chat_id, text):
    token = os.environ.get("TELEGRAM_BOT_TOKEN")  # RS8: solo desde variables de entorno
    if not token or not chat_id:
        return False
    try:
        r = requests.post(
            f"https://api.telegram.org/bot{token}/sendMessage",
            json={"chat_id": chat_id, "text": text},
            timeout=5,
        )
        return r.ok
    except requests.RequestException:
        return False


def notify_failed_logins(username, user_chat_id, attempts, lock_minutes):
    """Registra la alerta y avisa al administrador y al usuario afectado.

    No se incluye la contrasena ni datos sensibles en el mensaje.
    """
    msg = (
        f"Tempus: {attempts} intentos fallidos de inicio de sesion en la cuenta "
        f"'{username}'. Cuenta bloqueada {lock_minutes} min."
    )
    db = get_db()
    db.execute(
        "INSERT INTO security_alerts (username, message) VALUES (?, ?)", (username, msg)
    )
    db.commit()
    _send(os.environ.get("TELEGRAM_ADMIN_CHAT_ID"), msg)
    _send(user_chat_id, msg)
