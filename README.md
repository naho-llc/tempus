# Tempus

Gestor de tareas y calendario para estudiantes, desarrollado con enfoque DevSecOps
(Desarrollo de Software Seguro, EPN, 2026-B). Stack: Flask + SQLite + HTML/Bootstrap (PWA).

> Las pruebas de seguridad (SQL Injection, XSS, Input Validation) se hacen solo en localhost.

## Ejecutar en local (Windows, PowerShell)

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env        # y completa los valores
flask --app run create-admin admin Admin12345   # crea el administrador
python run.py                 # http://127.0.0.1:5000
```

## Pruebas y SAST

```powershell
pytest -q
bandit -r app -ll
```

## Estructura

- `app/auth.py` registro, login, roles, bloqueo tras 3 fallos (RS1, RS6, RS7)
- `app/tasks.py` CRUD, busqueda parametrizada y calendario (RS2, RS4)
- `app/admin.py` panel de administracion
- `app/alerts.py` alertas por Telegram (RF6, RS8)
- `app/validators.py` reglas de validacion (RS3)
- `tests/` pruebas automaticas
- `.github/workflows/ci.yml` pipeline de GitHub Actions

## Pendiente

- Token CSRF en formularios
- OWASP ZAP en el pipeline
- Rama de laboratorio con versiones vulnerables para demostrar SQLi/XSS y su re-test
