from flask import Flask, render_template, request, jsonify, redirect, url_for, session, flash, send_file
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import sqlite3, json, os, io
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "senci_pro.db")
app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-key-before-deploying")
app.config["JSON_SORT_KEYS"] = False

GUNS = ["Desert Eagle","M1887","MP40","UMP","Woodpecker","AC80","AWM","SVD","SCAR","XM8","AK47","M4A1","M1014","MAG-7","Thompson","Vector","FAMAS","GROZA","M60","M249"]
DEFAULT_SENSI = {"general":195,"red_dot":188,"scope_2x":180,"scope_4x":172,"sniper":105,"free_look":150,"fire_button":52,"dpi":480}
DEVICES = ["Realme","Samsung","Xiaomi","Redmi","Vivo","Oppo","iPhone","Infinix","Tecno","OnePlus","Motorola","Google Pixel","Other"]

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with db() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE NOT NULL, password_hash TEXT NOT NULL, role TEXT NOT NULL DEFAULT 'user', created_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS profiles(id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, name TEXT NOT NULL, device TEXT, ram TEXT, play_style TEXT, settings TEXT NOT NULL, created_at TEXT NOT NULL, FOREIGN KEY(user_id) REFERENCES users(id));
        CREATE TABLE IF NOT EXISTS devices(id INTEGER PRIMARY KEY AUTOINCREMENT, brand TEXT NOT NULL, model TEXT NOT NULL, ram TEXT DEFAULT '', screen_hz TEXT DEFAULT '', notes TEXT DEFAULT '');
        CREATE TABLE IF NOT EXISTS orders(id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, contact TEXT NOT NULL, device TEXT, request TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'Pending', created_at TEXT NOT NULL);
        """)
        admin = con.execute("SELECT id FROM users WHERE username='admin'").fetchone()
        if not admin:
            con.execute("INSERT INTO users(username,password_hash,role,created_at) VALUES(?,?,?,?)",
                        ("admin", generate_password_hash(os.environ.get("ADMIN_PASSWORD","ChangeMe123!")), "admin", datetime.utcnow().isoformat()))
        if con.execute("SELECT COUNT(*) FROM devices").fetchone()[0] == 0:
            seeds = [("Realme","C71","6 GB","90 Hz","Sample device record; verify device specifications."),
                     ("Samsung","Galaxy A54 5G","8 GB","120 Hz","Sample device record."),
                     ("Xiaomi","Redmi Note series","","","Add exact model details before generating a profile.")]
            con.executemany("INSERT INTO devices(brand,model,ram,screen_hz,notes) VALUES(?,?,?,?,?)", seeds)

def login_required(fn):
    @wraps(fn)
    def wrapped(*args, **kwargs):
        if not session.get("user_id"):
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapped

def admin_required(fn):
    @wraps(fn)
    def wrapped(*args, **kwargs):
        if session.get("role") != "admin":
            flash("Admin access required.", "error")
            return redirect(url_for("dashboard"))
        return fn(*args, **kwargs)
    return wrapped

@app.route("/")
def index():
    return render_template("index.html", logged_in=bool(session.get("user_id")))

@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username","").strip()
        password = request.form.get("password","")
        if len(username) < 3 or len(password) < 8:
            flash("Username must be 3+ characters and password at least 8 characters.", "error")
        else:
            try:
                with db() as con:
                    con.execute("INSERT INTO users(username,password_hash,role,created_at) VALUES(?,?,?,?)",
                                (username,generate_password_hash(password),"user",datetime.utcnow().isoformat()))
                flash("Account created. Please sign in.", "success")
                return redirect(url_for("login"))
            except sqlite3.IntegrityError:
                flash("That username is already taken.", "error")
    return render_template("auth.html", mode="register")

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        with db() as con:
            user = con.execute("SELECT * FROM users WHERE username=?", (request.form.get("username","").strip(),)).fetchone()
        if user and check_password_hash(user["password_hash"], request.form.get("password","")):
            session.update(user_id=user["id"], username=user["username"], role=user["role"])
            return redirect(url_for("dashboard"))
        flash("Incorrect username or password.", "error")
    return render_template("auth.html", mode="login")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))

@app.route("/dashboard")
@login_required
def dashboard():
    with db() as con:
        profiles = con.execute("SELECT * FROM profiles WHERE user_id=? ORDER BY id DESC", (session["user_id"],)).fetchall()
        devices = con.execute("SELECT * FROM devices ORDER BY brand,model").fetchall()
    return render_template("dashboard.html", profiles=profiles, devices=devices, username=session["username"], is_admin=session.get("role")=="admin", guns=GUNS, brands=DEVICES)

@app.post("/api/generate")
@login_required
def generate():
    data = request.get_json(silent=True) or {}
    device = str(data.get("device","Other"))[:80]
    ram = str(data.get("ram","Unknown"))[:20]
    style = str(data.get("style","Balanced"))[:30]
    # Deterministic, explainable recommendation ranges; values are suggestions, not game telemetry.
    presets = {
        "Balanced": (195,188,180,172,105,150,52),
        "Rush": (198,192,184,176,110,155,55),
        "Long Range": (188,180,170,160,95,145,48),
        "Precision": (190,184,176,166,100,148,50)
    }
    vals = presets.get(style, presets["Balanced"])
    # Small, conservative adjustment based on selected RAM tier; bounded to game slider range.
    ram_text = ram.lower()
    offset = 1 if ("8" in ram_text or "12" in ram_text or "16" in ram_text) else 0
    keys = ["general","red_dot","scope_2x","scope_4x","sniper","free_look","fire_button"]
    settings = {k:max(0,min(200,v+offset)) for k,v in zip(keys,vals)}
    settings["dpi"] = 480 if "6" in ram_text else 520
    gun_values = {gun: {"drag": max(0,min(200, settings["general"] + ((i%5)-2)*2)),
                        "scope": max(0,min(200, settings["red_dot"] + ((i%3)-1)*3))}
                  for i,gun in enumerate(GUNS)}
    return jsonify({"device":device,"ram":ram,"style":style,"settings":settings,"guns":gun_values,
                    "notice":"Starting-point recommendations only. Tune in Training Mode; no setting can guarantee headshots or change game aim-lock."})

@app.post("/api/profiles")
@login_required
def save_profile():
    data = request.get_json(silent=True) or {}
    name = str(data.get("name","My Profile")).strip()[:60] or "My Profile"
    settings = data.get("settings")
    if not isinstance(settings, dict):
        return jsonify(error="Invalid settings"), 400
    with db() as con:
        con.execute("INSERT INTO profiles(user_id,name,device,ram,play_style,settings,created_at) VALUES(?,?,?,?,?,?,?)",
                    (session["user_id"],name,str(data.get("device",""))[:80],str(data.get("ram",""))[:20],
                     str(data.get("style",""))[:30],json.dumps(settings),datetime.utcnow().isoformat()))
    return jsonify(ok=True)

@app.get("/api/profiles/<int:profile_id>")
@login_required
def get_profile(profile_id):
    with db() as con:
        row = con.execute("SELECT * FROM profiles WHERE id=? AND user_id=?", (profile_id,session["user_id"])).fetchone()
    if not row: return jsonify(error="Not found"),404
    return jsonify({"id":row["id"],"name":row["name"],"device":row["device"],"settings":json.loads(row["settings"])})

@app.delete("/api/profiles/<int:profile_id>")
@login_required
def delete_profile(profile_id):
    with db() as con:
        con.execute("DELETE FROM profiles WHERE id=? AND user_id=?", (profile_id,session["user_id"]))
    return jsonify(ok=True)

@app.post("/api/orders")
@login_required
def create_order():
    data = request.get_json(silent=True) or {}
    contact = str(data.get("contact","")).strip()[:120]
    request_text = str(data.get("request","")).strip()[:1000]
    if not contact or not request_text: return jsonify(error="Contact and request are required."),400
    with db() as con:
        con.execute("INSERT INTO orders(user_id,contact,device,request,created_at) VALUES(?,?,?,?,?)",
                    (session["user_id"],contact,str(data.get("device",""))[:80],request_text,datetime.utcnow().isoformat()))
    return jsonify(ok=True)

@app.get("/api/export/<int:profile_id>")
@login_required
def export_profile(profile_id):
    with db() as con:
        row = con.execute("SELECT * FROM profiles WHERE id=? AND user_id=?", (profile_id,session["user_id"])).fetchone()
    if not row: return "Not found",404
    payload = {"name":row["name"],"device":row["device"],"settings":json.loads(row["settings"])}
    return send_file(io.BytesIO(json.dumps(payload,indent=2).encode()), mimetype="application/json",
                     as_attachment=True, download_name=f"sensi-profile-{profile_id}.json")

@app.route("/admin")
@login_required
@admin_required
def admin():
    with db() as con:
        devices = con.execute("SELECT * FROM devices ORDER BY id DESC").fetchall()
        orders = con.execute("SELECT orders.*,users.username FROM orders LEFT JOIN users ON users.id=orders.user_id ORDER BY orders.id DESC").fetchall()
        users = con.execute("SELECT id,username,role,created_at FROM users ORDER BY id DESC").fetchall()
    return render_template("admin.html", devices=devices, orders=orders, users=users)

@app.post("/admin/device")
@login_required
@admin_required
def add_device():
    brand=request.form.get("brand","").strip()[:50]; model=request.form.get("model","").strip()[:80]
    if brand and model:
        with db() as con:
            con.execute("INSERT INTO devices(brand,model,ram,screen_hz,notes) VALUES(?,?,?,?,?)",
                        (brand,model,request.form.get("ram","")[:20],request.form.get("hz","")[:20],request.form.get("notes","")[:200]))
    return redirect(url_for("admin"))

@app.post("/admin/order/<int:order_id>")
@login_required
@admin_required
def update_order(order_id):
    status=request.form.get("status","Pending")
    if status not in ("Pending","In Progress","Completed","Cancelled"): status="Pending"
    with db() as con: con.execute("UPDATE orders SET status=? WHERE id=?",(status,order_id))
    return redirect(url_for("admin"))

@app.route("/health")
def health():
    return jsonify(status="ok",app="FF Advance Senci Pro")

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT",5000)), debug=False)
