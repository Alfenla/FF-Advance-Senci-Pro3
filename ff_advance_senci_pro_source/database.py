import json, sqlite3
from pathlib import Path
DB = Path(__file__).resolve().parent / "profiles.db"

def connect():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with connect() as con:
        con.execute("CREATE TABLE IF NOT EXISTS profiles (id INTEGER PRIMARY KEY AUTOINCREMENT, created_at TEXT DEFAULT CURRENT_TIMESTAMP, device_json TEXT NOT NULL, result_json TEXT NOT NULL)")

def save_profile(device, result):
    with connect() as con:
        cur = con.execute("INSERT INTO profiles(device_json,result_json) VALUES (?,?)", (json.dumps(device), json.dumps(result)))
        return cur.lastrowid

def list_profiles():
    with connect() as con:
        rows = con.execute("SELECT id,created_at,device_json,result_json FROM profiles ORDER BY id DESC LIMIT 50").fetchall()
        return [{"id": r["id"], "created_at": r["created_at"], "device": json.loads(r["device_json"]), "result": json.loads(r["result_json"])} for r in rows]

def delete_profile(profile_id):
    with connect() as con:
        cur = con.execute("DELETE FROM profiles WHERE id=?", (profile_id,))
        return cur.rowcount > 0
