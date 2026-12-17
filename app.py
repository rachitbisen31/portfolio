import os, re
from functools import wraps
from datetime import datetime
from dotenv import load_dotenv
from flask import (Flask, render_template, request, jsonify, session,
                   redirect, url_for, send_from_directory, abort)
from flask_sqlalchemy import SQLAlchemy
load_dotenv()
app = Flask(__name__)
db_url = os.getenv("DATABASE_URL", "sqlite:///dev.db").replace("postgres://", "postgresql://", 1)
app.config.update(SECRET_KEY=os.getenv("SECRET_KEY") or os.urandom(32),
    SQLALCHEMY_DATABASE_URI=db_url, SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax", SESSION_COOKIE_SECURE=os.getenv("FLASK_ENV") == "production")
db = SQLAlchemy(app)

class Project(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120), nullable=False)
    summary = db.Column(db.Text, default="")
    problem = db.Column(db.Text, default="")
    solution = db.Column(db.Text, default="")
    features = db.Column(db.Text, default="")      # one per line
    tech = db.Column(db.String(255), default="")   # comma separated
    image_url = db.Column(db.String(500), default="")
    screenshots = db.Column(db.Text, default="")   # one URL per line
    github_url = db.Column(db.String(500), default="")
    live_url = db.Column(db.String(500), default="")
    is_placeholder = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    FIELDS = ["title","summary","problem","solution","features","tech","image_url",
              "screenshots","github_url","live_url","is_placeholder"]
    def to_dict(self):
        return {"id": self.id, **{f: getattr(self, f) for f in self.FIELDS}}

class Message(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(200), nullable=False)
    subject = db.Column(db.String(200), nullable=False)
    body = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Setting(db.Model):
    key = db.Column(db.String(60), primary_key=True)
    value = db.Column(db.Text, default="")

DEFAULTS = {"name": "[Your Name]", "about": "Write your introduction here.",
    "academics": "GH Raisoni College of Engineering, Computer Science Engineering (IoT), CGPA 7.02.",
    "interests": "IoT, Python, web development.", "goals": "Describe your career goals.",
    "journey": "Describe your personal development journey.",
    "github": "", "linkedin": "", "email": ""}
def settings():
    d = dict(DEFAULTS); d.update({s.key: s.value for s in Setting.query.all()}); return d

SAMPLES = [("Sample Project One","Placeholder: replace with a real project from the admin dashboard."),
           ("Sample Project Two","Placeholder: replace with a real project from the admin dashboard."),
           ("Sample Project Three","Placeholder: replace with a real project from the admin dashboard.")]
with app.app_context():
    db.create_all()
    if not Project.query.count():
        for t, s in SAMPLES:
            db.session.add(Project(title=t, summary=s, problem="Placeholder problem statement.",
              solution="Placeholder solution.", features="Feature one\nFeature two", tech="Python, Flask"))
        db.session.commit()

def admin_required(f):
    @wraps(f)
    def w(*a, **k):
        if not session.get("admin"):
            if request.path.startswith("/api/"): return jsonify(error="Unauthorized"), 401
            return redirect(url_for("login"))
        return f(*a, **k)
    return w

def csrf_ok():
    return request.headers.get("X-CSRF-Token") == session.get("csrf")

@app.after_request
def headers(r):
    r.headers["X-Content-Type-Options"] = "nosniff"; r.headers["X-Frame-Options"] = "DENY"; return r

@app.route("/")
def index():
    return render_template("index.html", s=settings(), projects=Project.query.order_by(Project.id).all(),
                           has_resume=os.path.exists(os.path.join(app.static_folder, "resume.pdf")))

@app.route("/project/<int:pid>")
def project(pid):
    return render_template("project.html", p=db.get_or_404(Project, pid), s=settings())

@app.route("/resume")
def resume():
    if not os.path.exists(os.path.join(app.static_folder, "resume.pdf")): abort(404)
    return send_from_directory(app.static_folder, "resume.pdf", as_attachment=True)

@app.route("/api/projects")
def api_projects():
    return jsonify([p.to_dict() for p in Project.query.order_by(Project.id)])

EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
@app.route("/api/contact", methods=["POST"])
def contact():
    d = request.get_json(silent=True) or {}
    name, email, subj, body = (str(d.get(k, "")).strip() for k in ("name","email","subject","message"))
    if not (name and subj and body) or not EMAIL.match(email) or len(body) > 5000:
        return jsonify(error="Please fill every field with a valid email address."), 400
    db.session.add(Message(name=name[:120], email=email[:200], subject=subj[:200], body=body)); db.session.commit()
    return jsonify(ok=True)

@app.route("/admin/login", methods=["GET", "POST"])
def login():
    err = None
    if request.method == "POST":
        u, p = os.getenv("ADMIN_USERNAME"), os.getenv("ADMIN_PASSWORD")
        if u and p and request.form.get("username") == u and request.form.get("password") == p:
            session.clear(); session["admin"] = True; session["csrf"] = os.urandom(16).hex()
            return redirect(url_for("admin"))
        err = "Incorrect username or password."
    return render_template("admin_login.html", err=err)

@app.route("/admin/logout")
def logout():
    session.clear(); return redirect(url_for("index"))

@app.route("/admin")
@admin_required
def admin():
    return render_template("admin.html", csrf=session["csrf"], s=settings())

@app.route("/api/admin/messages")
@admin_required
def messages():
    return jsonify([{"id": m.id, "name": m.name, "email": m.email, "subject": m.subject,
        "body": m.body, "created_at": m.created_at.isoformat()} for m in Message.query.order_by(Message.id.desc())])

@app.route("/api/admin/projects", methods=["POST"])
@app.route("/api/admin/projects/<int:pid>", methods=["PUT", "DELETE"])
@admin_required
def admin_projects(pid=None):
    if not csrf_ok(): return jsonify(error="Bad CSRF token"), 403
    if request.method == "DELETE":
        db.session.delete(db.get_or_404(Project, pid)); db.session.commit(); return jsonify(ok=True)
    d = request.get_json(silent=True) or {}
    if not str(d.get("title", "")).strip(): return jsonify(error="Title is required."), 400
    p = db.get_or_404(Project, pid) if pid else Project()
    for f in Project.FIELDS:
        if f in d: setattr(p, f, bool(d[f]) if f == "is_placeholder" else str(d[f]).strip())
    db.session.add(p); db.session.commit(); return jsonify(p.to_dict())

@app.route("/api/admin/settings", methods=["PUT"])
@admin_required
def admin_settings():
    if not csrf_ok(): return jsonify(error="Bad CSRF token"), 403
    for k, v in (request.get_json(silent=True) or {}).items():
        if k in DEFAULTS:
            row = db.session.get(Setting, k) or Setting(key=k); row.value = str(v); db.session.add(row)
    db.session.commit(); return jsonify(ok=True)

if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_ENV") != "production")
