import os
from datetime import datetime, timezone
from functools import wraps

from flask import Flask, jsonify, render_template, request, session, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "change-this-secret-before-deployment")
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv(
    "DATABASE_URL", "sqlite:///cloudpulse.db"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["AGENT_API_KEY"] = os.getenv("AGENT_API_KEY", "change-this-agent-key")
app.config["ADMIN_USERNAME"] = os.getenv("ADMIN_USERNAME", "admin")
app.config["ADMIN_PASSWORD_HASH"] = os.getenv(
    "ADMIN_PASSWORD_HASH",
    generate_password_hash(os.getenv("ADMIN_PASSWORD", "ChangeMe123!"))
)

db = SQLAlchemy(app)


class Server(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    host = db.Column(db.String(255), nullable=False, unique=True)
    operating_system = db.Column(db.String(120), default="Unknown")
    status = db.Column(db.String(30), default="offline")
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    last_seen = db.Column(db.DateTime, nullable=True)
    metrics = db.relationship("PerformanceLog", backref="server", lazy=True,
                              cascade="all, delete-orphan")


class PerformanceLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    server_id = db.Column(db.Integer, db.ForeignKey("server.id"), nullable=False)
    cpu_percent = db.Column(db.Float, default=0)
    ram_percent = db.Column(db.Float, default=0)
    disk_percent = db.Column(db.Float, default=0)
    network_in_bytes = db.Column(db.BigInteger, default=0)
    network_out_bytes = db.Column(db.BigInteger, default=0)
    recorded_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))


class Alert(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    server_id = db.Column(db.Integer, db.ForeignKey("server.id"), nullable=True)
    title = db.Column(db.String(180), nullable=False)
    severity = db.Column(db.String(20), default="warning")
    message = db.Column(db.Text, default="")
    is_resolved = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))


def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("logged_in"):
            if request.path.startswith("/api/"):
                return jsonify({"error": "Authentication required"}), 401
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper


def agent_key_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        supplied = request.headers.get("X-Agent-Key", "")
        expected = app.config["AGENT_API_KEY"]
        if not expected or supplied != expected:
            return jsonify({"error": "Invalid agent API key"}), 401
        return fn(*args, **kwargs)
    return wrapper


@app.get("/login")
def login():
    return render_template("login.html")


@app.post("/login")
def login_post():
    username = request.form.get("username", "")
    password = request.form.get("password", "")
    if (username == app.config["ADMIN_USERNAME"] and
            check_password_hash(app.config["ADMIN_PASSWORD_HASH"], password)):
        session["logged_in"] = True
        session["username"] = username
        return redirect(url_for("index"))
    flash("Kullanıcı adı veya parola hatalı.", "error")
    return redirect(url_for("login"))


@app.get("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.get("/")
@login_required
def index():
    return render_template("index.html", username=session.get("username", "admin"))


@app.get("/api/overview")
@login_required
def overview():
    servers = Server.query.order_by(Server.id.desc()).all()
    latest = {}
    for server in servers:
        metric = (PerformanceLog.query.filter_by(server_id=server.id)
                  .order_by(PerformanceLog.recorded_at.desc()).first())
        latest[server.id] = metric
    return jsonify({
        "total_servers": len(servers),
        "online_servers": sum(1 for s in servers if s.status == "online"),
        "active_alerts": Alert.query.filter_by(is_resolved=False).count(),
        "servers": [{
            "id": s.id, "name": s.name, "host": s.host,
            "os": s.operating_system, "status": s.status,
            "last_seen": s.last_seen.isoformat() if s.last_seen else None,
            "metrics": ({
                "cpu": latest[s.id].cpu_percent,
                "ram": latest[s.id].ram_percent,
                "disk": latest[s.id].disk_percent
            } if latest[s.id] else None)
        } for s in servers]
    })


@app.get("/api/servers")
@login_required
def list_servers():
    return jsonify([{
        "id": s.id, "name": s.name, "host": s.host,
        "os": s.operating_system, "status": s.status
    } for s in Server.query.order_by(Server.id.desc()).all()])


@app.post("/api/servers")
@login_required
def create_server():
    data = request.get_json(silent=True) or {}
    name, host = data.get("name", "").strip(), data.get("host", "").strip()
    if not name or not host:
        return jsonify({"error": "name ve host alanları zorunludur"}), 400
    if Server.query.filter_by(host=host).first():
        return jsonify({"error": "Bu adres zaten kayıtlı"}), 409
    server = Server(name=name, host=host,
                    operating_system=data.get("os", "Unknown"))
    db.session.add(server)
    db.session.commit()
    return jsonify({"id": server.id, "message": "Sunucu eklendi"}), 201


@app.delete("/api/servers/<int:server_id>")
@login_required
def delete_server(server_id):
    server = db.get_or_404(Server, server_id)
    db.session.delete(server)
    db.session.commit()
    return jsonify({"message": "Sunucu silindi"})


@app.post("/api/agent/heartbeat")
@agent_key_required
def agent_heartbeat():
    data = request.get_json(silent=True) or {}
    host = data.get("host", "").strip()
    if not host:
        return jsonify({"error": "host alanı zorunludur"}), 400
    server = Server.query.filter_by(host=host).first()
    if not server:
        server = Server(name=data.get("name") or host, host=host,
                        operating_system=data.get("os", "Unknown"))
        db.session.add(server)
    server.status = "online"
    server.last_seen = datetime.now(timezone.utc)
    server.operating_system = data.get("os", server.operating_system)
    db.session.commit()
    return jsonify({"server_id": server.id, "status": "online"})


@app.post("/api/agent/metrics")
@agent_key_required
def agent_metrics():
    data = request.get_json(silent=True) or {}
    host = data.get("host", "").strip()
    server = Server.query.filter_by(host=host).first()
    if not server:
        return jsonify({"error": "Önce heartbeat ile sunucuyu kaydedin"}), 404
    try:
        metric = PerformanceLog(
            server_id=server.id,
            cpu_percent=max(0, min(100, float(data.get("cpu_percent", 0)))),
            ram_percent=max(0, min(100, float(data.get("ram_percent", 0)))),
            disk_percent=max(0, min(100, float(data.get("disk_percent", 0)))),
            network_in_bytes=int(data.get("network_in_bytes", 0)),
            network_out_bytes=int(data.get("network_out_bytes", 0))
        )
    except (TypeError, ValueError):
        return jsonify({"error": "Metrik değerleri sayısal olmalıdır"}), 400
    server.status = "online"
    server.last_seen = datetime.now(timezone.utc)
    db.session.add(metric)
    db.session.commit()
    return jsonify({"message": "Metrikler kaydedildi"}), 201


@app.get("/api/alerts")
@login_required
def list_alerts():
    alerts = Alert.query.order_by(Alert.created_at.desc()).limit(100).all()
    return jsonify([{
        "id": a.id, "title": a.title, "severity": a.severity,
        "message": a.message, "resolved": a.is_resolved,
        "created_at": a.created_at.isoformat()
    } for a in alerts])


@app.post("/api/alerts/<int:alert_id>/resolve")
@login_required
def resolve_alert(alert_id):
    alert = db.get_or_404(Alert, alert_id)
    alert.is_resolved = True
    db.session.commit()
    return jsonify({"message": "Alarm çözüldü olarak işaretlendi"})


@app.get("/health")
def health():
    return jsonify({"status": "ok", "service": "CloudPulse API"})


with app.app_context():
    db.create_all()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=False)
