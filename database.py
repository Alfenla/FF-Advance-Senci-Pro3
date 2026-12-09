import json,sqlite3,os
from pathlib import Path
DB=Path(os.environ.get("FF_SENCI_DB",Path(__file__).resolve().parent/"profiles.db"))
def connect():
    DB.parent.mkdir(parents=True,exist_ok=True); c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; return c
def init_db():
    with connect() as c:
        c.execute("CREATE TABLE IF NOT EXISTS profiles(id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT NOT NULL DEFAULT 'My Profile',created_at TEXT DEFAULT CURRENT_TIMESTAMP,device_json TEXT NOT NULL,result_json TEXT NOT NULL)")
        cols={r["name"] for r in c.execute("PRAGMA table_info(profiles)")}
        if "name" not in cols: c.execute("ALTER TABLE profiles ADD COLUMN name TEXT NOT NULL DEFAULT 'My Profile'")
def save_profile(device,result,name="My Profile"):
    with connect() as c:
        cur=c.execute("INSERT INTO profiles(name,device_json,result_json) VALUES(?,?,?)",(str(name or "My Profile")[:60],json.dumps(device),json.dumps(result))); return cur.lastrowid
def list_profiles():
    with connect() as c:
        rows=c.execute("SELECT id,name,created_at,device_json,result_json FROM profiles ORDER BY id DESC LIMIT 50").fetchall()
        return [{"id":r["id"],"name":r["name"],"created_at":r["created_at"],"device":json.loads(r["device_json"]),"result":json.loads(r["result_json"])} for r in rows]
def get_profile(pid):
    with connect() as c:
        r=c.execute("SELECT id,name,created_at,device_json,result_json FROM profiles WHERE id=?",(pid,)).fetchone()
        return None if r is None else {"id":r["id"],"name":r["name"],"created_at":r["created_at"],"device":json.loads(r["device_json"]),"result":json.loads(r["result_json"])}
def delete_profile(pid):
    with connect() as c: return c.execute("DELETE FROM profiles WHERE id=?",(pid,)).rowcount>0
