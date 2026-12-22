CREATE TABLE monitored_objects (
 code TEXT PRIMARY KEY, name TEXT NOT NULL
);
CREATE TABLE sources (
 id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT UNIQUE NOT NULL, kind TEXT NOT NULL
);
CREATE TABLE collection_runs (
 id INTEGER PRIMARY KEY AUTOINCREMENT, started_at TEXT DEFAULT CURRENT_TIMESTAMP,
 status TEXT NOT NULL DEFAULT 'running', details TEXT
);
CREATE TABLE observations (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 object_code TEXT NOT NULL REFERENCES monitored_objects(code),
 source_id INTEGER NOT NULL REFERENCES sources(id),
 run_id INTEGER REFERENCES collection_runs(id),
 event_date TEXT NOT NULL, record_key TEXT NOT NULL, name TEXT,
 value1 REAL, value2 REAL, flag INTEGER, raw_json TEXT,
 UNIQUE(source_id,record_key,event_date)
);
CREATE INDEX idx_observations_date ON observations(event_date);
