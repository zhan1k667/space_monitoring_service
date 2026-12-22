from pathlib import Path
import logging
from monitoring.collectors import nasa_asteroids, launch_table
from monitoring.database import save_rows

LOG=logging.getLogger(__name__)

def update_data(db, config):
    run_id=db.execute("INSERT INTO collection_runs(status) VALUES ('running')").lastrowid
    db.commit()
    count=0; errors=[]
    try:
        rows=nasa_asteroids(config["nasa_api_key"],Path(config["cache_dir"]),
            config["days_ahead"],config["request_timeout"],config["retries"],config["cache_hours"])
        count += save_rows(db,"NASA NeoWs","API",rows,run_id)
    except Exception as exc:
        LOG.exception("Ошибка NASA API"); errors.append(f"NASA API: {exc}")
    try:
        table=launch_table(config["launches_url"],Path(config["cache_dir"]),
            config["request_timeout"],config["retries"],config["cache_hours"])
        records=[]
        for index,row in table.iterrows():
            records.append({"object_type":"launches","record_key":str(index),
                            "event_date":"2025","name":" | ".join(str(v) for v in row.values)})
        count += save_rows(db,"Wikipedia spaceflight table","HTML",records,run_id)
    except Exception as exc:
        LOG.exception("Ошибка HTML"); errors.append(f"Wikipedia HTML: {exc}")
    status="partial" if errors and count else ("failed" if errors else "success")
    db.execute("UPDATE collection_runs SET status=?,details=? WHERE id=?",
               (status,"; ".join(errors),run_id)); db.commit()
    return count,errors
