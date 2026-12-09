import json, sqlite3
from pathlib import Path
DB = Path(__file__).resolve().parent / "profiles.db"

def connect():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with connect() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS profiles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL DEFAULT 'My Profile',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            device_json TEXT NOT NULL,
            result_json TEXT NOT NULL)""")
        cols = {r["name"] for r in con.execute("PRAGMA table_info(profiles)")}
        if "name" not in cols:
            con.execute("ALTER TABLE profiles ADD COLUMN name TEXT NOT NULL DEFAULT 'My Profile'")

def save_profile(device, result, name="My Profile"):
    with connect() as con:
        cur = con.execute("INSERT INTO profiles(name,device_json,result_json) VALUES (?,?,?)",
                          (str(name)[:60] or "My Profile", json.dumps(device), json.dumps(result)))
        return cur.lastrowid

def list_profiles():
    with connect() as con:
        rows = con.execute("SELECT id,name,created_at,device_json,result_json FROM profiles ORDER BY id DESC LIMIT 50").fetchall()
        return [{"id": r["id"], "name": r["name"], "created_at": r["created_at"],
                 "device": json.loads(r["device_json"]), "result": json.loads(r["result_json"])} for r in rows]

def get_profile(profile_id):
    with connect() as con:
        row = con.execute("SELECT id,name,created_at,device_json,result_json FROM profiles WHERE id=?", (profile_id,)).fetchone()
        if not row: return None
        return {"id": row["id"], "name": row["name"], "created_at": row["created_at"],
                "device": json.loads(row["device_json"]), "result": json.loads(row["result_json"])}

def delete_profile(profile_id):
    with connect() as con:
        cur = con.execute("DELETE FROM profiles WHERE id=?", (profile_id,))
        return cur.rowcount > 0
