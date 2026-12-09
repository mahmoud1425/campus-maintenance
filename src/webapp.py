import os
from functools import wraps

from flask import (Flask, abort, flash, g, redirect, render_template, request,
                   session, url_for)

import db
import rules


def create_app(config=None):
    app = Flask(__name__)
    default_db = os.environ.get("DATABASE", os.path.join(os.getcwd(), "data", "app.db"))
    app.config.update(
        SECRET_KEY=os.environ.get("SECRET_KEY", "dev-secret-change-me"),
        DATABASE=default_db,
    )
    if config:
        app.config.update(config)
    os.makedirs(os.path.dirname(os.path.abspath(app.config["DATABASE"])), exist_ok=True)
    app.teardown_appcontext(db.close_db)
    with app.app_context():
        db.init_db()

    @app.before_request
    def load_user():
        user_id = session.get("user_id")
        g.user = None
        if user_id is not None:
            g.user = db.get_db().execute(
                "SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()

    def login_required(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if g.user is None:
                return redirect(url_for("login"))
            return view(*args, **kwargs)
        return wrapped

    def role_required(role):
        def decorator(view):
            @wraps(view)
            @login_required
            def wrapped(*args, **kwargs):
                if g.user["role"] != role:
                    abort(403)
                return view(*args, **kwargs)
            return wrapped
        return decorator

    def get_ticket_or_404(ticket_id):
        ticket = db.get_db().execute(
            """SELECT t.*, r.username AS reporter_name, tech.username AS technician_name
               FROM tickets t
               JOIN users r ON r.id = t.reporter_id
               LEFT JOIN users tech ON tech.id = t.technician_id
               WHERE t.id = ?""", (ticket_id,)).fetchone()
        if ticket is None:
            abort(404)
        return ticket

    @app.route("/health")
    def health():
        return {"status": "ok"}

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            user = db.get_db().execute(
                "SELECT * FROM users WHERE username = ?",
                (request.form.get("username", "").strip(),)).fetchone()
            if user is None:
                flash("Unknown user.")
            else:
                session.clear()
                session["user_id"] = user["id"]
                return redirect(url_for("index"))
        users = db.get_db().execute("SELECT * FROM users ORDER BY id").fetchall()
        return render_template("login.html", users=users)

    @app.route("/logout")
    def logout():
        session.clear()
        return redirect(url_for("login"))

    @app.route("/")
    @login_required
    def index():
        query = """SELECT t.*, tech.username AS technician_name
                   FROM tickets t LEFT JOIN users tech ON tech.id = t.technician_id"""
        if g.user["role"] == "reporter":
            rows = db.get_db().execute(
                query + " WHERE t.reporter_id = ? ORDER BY t.id DESC", (g.user["id"],))
        elif g.user["role"] == "technician":
            rows = db.get_db().execute(
                query + " WHERE t.technician_id = ? ORDER BY t.id DESC", (g.user["id"],))
        else:
            rows = db.get_db().execute(query + " ORDER BY t.id DESC")
        return render_template("tickets.html", tickets=rows.fetchall())

    @app.route("/tickets/new", methods=["GET", "POST"])
    @role_required("reporter")
    def new_ticket():
        if request.method == "POST":
            title = request.form.get("title", "").strip()
            category = request.form.get("category", "")
            location = request.form.get("location", "").strip()
            description = request.form.get("description", "").strip()
            errors = rules.validate_report(title, category, location)
            if errors:
                for error in errors:
                    flash(error)
                return render_template("new_ticket.html", categories=rules.CATEGORIES,
                                       form=request.form), 400
            database = db.get_db()
            cursor = database.execute(
                "INSERT INTO tickets (title, description, category, location, reporter_id)"
                " VALUES (?, ?, ?, ?, ?)",
                (title, description, category, location, g.user["id"]))
            database.commit()
            flash("Ticket created.")
            return redirect(url_for("ticket_detail", ticket_id=cursor.lastrowid))
        return render_template("new_ticket.html", categories=rules.CATEGORIES, form={})

    @app.route("/tickets/<int:ticket_id>")
    @login_required
    def ticket_detail(ticket_id):
        ticket = get_ticket_or_404(ticket_id)
        role = g.user["role"]
        allowed = (role == "admin"
                   or (role == "reporter" and ticket["reporter_id"] == g.user["id"])
                   or (role == "technician" and ticket["technician_id"] == g.user["id"]))
        if not allowed:
            abort(403)
        technicians = []
        if role == "admin" and ticket["status"] == "Open":
            technicians = db.get_db().execute(
                "SELECT * FROM users WHERE role = 'technician'").fetchall()
        return render_template("ticket.html", ticket=ticket, technicians=technicians,
                               next_status=rules.next_status(ticket["status"]))

    @app.route("/tickets/<int:ticket_id>/assign", methods=["POST"])
    @role_required("admin")
    def assign(ticket_id):
        ticket = get_ticket_or_404(ticket_id)
        database = db.get_db()
        technician = database.execute(
            "SELECT * FROM users WHERE id = ?",
            (request.form.get("technician_id", type=int),)).fetchone()
        try:
            if technician is None:
                raise rules.RuleError("Please choose a technician.")
            rules.check_assignment(ticket["status"], technician["role"])
        except rules.RuleError as error:
            flash(str(error))
        else:
            database.execute(
                "UPDATE tickets SET technician_id = ?, status = 'Assigned' WHERE id = ?",
                (technician["id"], ticket_id))
            database.commit()
            flash(f"Ticket assigned to {technician['username']}.")
        return redirect(url_for("ticket_detail", ticket_id=ticket_id))

    @app.route("/tickets/<int:ticket_id>/status", methods=["POST"])
    @role_required("technician")
    def change_status(ticket_id):
        ticket = get_ticket_or_404(ticket_id)
        new_status = request.form.get("status", "")
        try:
            rules.check_status_change(ticket["status"], new_status, ticket["technician_id"],
                                      g.user["id"], g.user["role"])
        except rules.RuleError as error:
            flash(str(error))
            if ticket["technician_id"] != g.user["id"]:
                return redirect(url_for("index"))
        else:
            database = db.get_db()
            database.execute("UPDATE tickets SET status = ? WHERE id = ?",
                             (new_status, ticket_id))
            database.commit()
            flash(f"Status changed to {new_status}.")
        return redirect(url_for("ticket_detail", ticket_id=ticket_id))

    return app
