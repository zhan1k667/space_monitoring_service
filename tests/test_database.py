from monitoring.database import add_object,save_rows

def test_tables_exist(db):
    tables={r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    assert {"monitored_objects","sources","collection_runs","observations"} <= tables
def test_add_object(db):
    add_object(db,"launches","Launches")
    assert db.execute("SELECT name FROM monitored_objects WHERE code='launches'").fetchone()[0]=="Launches"
def test_update_object(db):
    add_object(db,"asteroid","Near Earth Objects")
    assert db.execute("SELECT name FROM monitored_objects WHERE code='asteroid'").fetchone()[0]=="Near Earth Objects"
def test_save_row(db):
    run=db.execute("INSERT INTO collection_runs(status) VALUES ('running')").lastrowid
    n=save_rows(db,"NASA NeoWs","API",[{"object_type":"asteroid","record_key":"123","event_date":"2025-01-01","name":"Test","diameter_max_km":1.2}],run)
    assert n==1
def test_foreign_keys_on(db):
    assert db.execute("PRAGMA foreign_keys").fetchone()[0]==1
def test_migrations_recorded(db):
    assert db.execute("SELECT COUNT(*) FROM schema_migrations").fetchone()[0]>=2
