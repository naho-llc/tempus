from collections import defaultdict

from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from .auth import login_required
from .db import get_db
from .validators import PRIORITIES, validate_search, validate_task

bp = Blueprint("tasks", __name__)


def _own_task(task_id):
    """RS2: solo se accede a tareas del usuario autenticado."""
    task = get_db().execute(
        "SELECT * FROM tasks WHERE id = ? AND user_id = ?", (task_id, g.user["id"])
    ).fetchone()
    if task is None:
        abort(404)
    return task


@bp.route("/")
@login_required
def index():
    q, errors = validate_search(request.args.get("q", ""))
    for e in errors:
        flash(e)
    db = get_db()
    if q and not errors:
        like = f"%{q}%"
        # RS4: consulta parametrizada (nunca concatenar texto del usuario)
        rows = db.execute(
            "SELECT * FROM tasks WHERE user_id = ? AND (title LIKE ? OR description LIKE ?) ORDER BY due_date",
            (g.user["id"], like, like),
        ).fetchall()
    else:
        rows = db.execute(
            "SELECT * FROM tasks WHERE user_id = ? ORDER BY due_date", (g.user["id"],)
        ).fetchall()
    return render_template("tasks.html", tasks=rows, q=q)


@bp.route("/calendar")
@login_required
def calendar():
    rows = get_db().execute(
        "SELECT * FROM tasks WHERE user_id = ? ORDER BY due_date", (g.user["id"],)
    ).fetchall()
    by_date = defaultdict(list)
    for r in rows:
        by_date[r["due_date"]].append(r)
    return render_template("calendar.html", by_date=dict(by_date))


def _save(task=None):
    f = request.form
    errors = validate_task(f.get("title"), f.get("description"), f.get("due_date"), f.get("priority"))
    if errors:
        for e in errors:
            flash(e)
        return render_template("task_form.html", task=f, priorities=PRIORITIES), 400
    data = (f["title"].strip(), f.get("description", "").strip(), f["due_date"], f["priority"])
    db = get_db()
    if task is None:
        db.execute(
            "INSERT INTO tasks (user_id, title, description, due_date, priority) VALUES (?, ?, ?, ?, ?)",
            (g.user["id"],) + data,
        )
    else:
        db.execute(
            "UPDATE tasks SET title = ?, description = ?, due_date = ?, priority = ? WHERE id = ? AND user_id = ?",
            data + (task["id"], g.user["id"]),
        )
    db.commit()
    return redirect(url_for("tasks.index"))


@bp.route("/tasks/new", methods=["GET", "POST"])
@login_required
def create():
    if request.method == "POST":
        return _save()
    return render_template("task_form.html", task={}, priorities=PRIORITIES)


@bp.route("/tasks/<int:task_id>/edit", methods=["GET", "POST"])
@login_required
def edit(task_id):
    task = _own_task(task_id)
    if request.method == "POST":
        return _save(task)
    return render_template("task_form.html", task=task, priorities=PRIORITIES)


@bp.route("/tasks/<int:task_id>/delete", methods=["POST"])
@login_required
def delete(task_id):
    _own_task(task_id)
    db = get_db()
    db.execute("DELETE FROM tasks WHERE id = ? AND user_id = ?", (task_id, g.user["id"]))
    db.commit()
    return redirect(url_for("tasks.index"))
