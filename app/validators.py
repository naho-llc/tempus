"""Reglas de validacion de entradas (RS3). Se aplican siempre en el servidor."""
import re
from datetime import date

PRIORITIES = ("baja", "media", "alta")
USERNAME_RE = re.compile(r"^[A-Za-z0-9_.-]{3,30}$")
CONTROL_CHARS_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")
MIN_DATE = date(2020, 1, 1)
MAX_DATE = date(2100, 12, 31)


def validate_credentials(username, password):
    errors = []
    if not USERNAME_RE.match(username or ""):
        errors.append("Usuario: 3 a 30 caracteres (letras, numeros, _ . -).")
    pw = password or ""
    if len(pw) < 8 or len(pw) > 128:
        errors.append("Contrasena: entre 8 y 128 caracteres.")
    elif not (re.search(r"[A-Za-z]", pw) and re.search(r"\d", pw)):
        errors.append("Contrasena: debe incluir letras y numeros.")
    return errors


def validate_telegram_chat_id(value):
    if value and not re.fullmatch(r"-?\d{5,15}", value):
        return ["Telegram chat id: solo numeros (5 a 15 digitos)."]
    return []


def validate_task(title, description, due_date, priority):
    errors = []
    title = (title or "").strip()
    description = (description or "").strip()
    if not 1 <= len(title) <= 100:
        errors.append("Titulo: obligatorio, maximo 100 caracteres.")
    if len(description) > 500:
        errors.append("Descripcion: maximo 500 caracteres.")
    if CONTROL_CHARS_RE.search(title) or CONTROL_CHARS_RE.search(description):
        errors.append("El texto contiene caracteres no permitidos.")
    try:
        d = date.fromisoformat(due_date or "")
        if not MIN_DATE <= d <= MAX_DATE:
            errors.append("Fecha limite fuera de rango (2020-2100).")
    except ValueError:
        errors.append("Fecha limite invalida (formato AAAA-MM-DD).")
    if priority not in PRIORITIES:
        errors.append("Prioridad invalida.")
    return errors


def validate_search(q):
    q = (q or "").strip()
    if len(q) > 50 or CONTROL_CHARS_RE.search(q):
        return q[:50], ["Busqueda: maximo 50 caracteres validos."]
    return q, []
