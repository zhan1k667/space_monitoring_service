from pathlib import Path
import sqlite3

MIGRATIONS = Path(__file__).parent / "migrations"

def connect(path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    return db

def migrate(db):
    db.execute("CREATE TABLE IF NOT EXISTS schema_migrations(version INTEGER PRIMARY KEY)")
    applied = {r[0] for r in db.execute("SELECT version FROM schema_migrations")}
    for file in sorted(MIGRATIONS.glob("*.sql")):
        version = int(file.name.split("_", 1)[0])
        if version not in applied:
            db.executescript(file.read_text(encoding="utf-8"))
            db.execute("INSERT INTO schema_migrations(version) VALUES (?)", (version,))
            db.commit()

def add_object(db, code, name):
    db.execute("""INSERT INTO monitored_objects(code,name) VALUES (?,?)
                  ON CONFLICT(code) DO UPDATE SET name=excluded.name""",
               (code.lower(), name))
    db.commit()

def save_rows(db, source_name, kind, rows, run_id):
    db.execute("INSERT OR IGNORE INTO sources(name,kind) VALUES (?,?)", (source_name, kind))
    source_id = db.execute("SELECT id FROM sources WHERE name=?", (source_name,)).fetchone()[0]
    count = 0
    for row in rows:
        db.execute("""INSERT INTO observations
        (object_code,source_id,run_id,event_date,record_key,name,value1,value2,flag,raw_json)
        VALUES (?,?,?,?,?,?,?,?,?,?)
        ON CONFLICT(source_id,record_key,event_date) DO UPDATE SET
        name=excluded.name,value1=excluded.value1,value2=excluded.value2,
        flag=excluded.flag,raw_json=excluded.raw_json""",
        (row.get("object_type", "launches"), source_id, run_id,
         str(row.get("event_date", "")), str(row.get("record_key", "")),
         str(row.get("name", "")), row.get("diameter_max_km"),
         row.get("miss_distance_km"), row.get("potentially_hazardous"),
         __import__("json").dumps(row, ensure_ascii=False, default=str)))
        count += 1
    db.commit()
    return count
