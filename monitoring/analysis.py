from pathlib import Path
import sqlite3
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

def load_frame(db: sqlite3.Connection):
    return pd.read_sql_query("""
      SELECT o.event_date,o.record_key,o.name,o.value1 AS diameter_max_km,
             o.value2 AS miss_distance_km,o.flag,s.name AS source
      FROM observations o JOIN sources s ON s.id=o.source_id
      ORDER BY o.event_date
    """, db)

def analyze(frame: pd.DataFrame):
    result = frame.copy()
    if result.empty:
        return result
    result["event_date"] = pd.to_datetime(result["event_date"], errors="coerce")
    result["month"] = result["event_date"].dt.to_period("M").astype(str)
    result["monthly_count"] = result.groupby("month")["record_key"].transform("count")
    if "diameter_max_km" in result:
        result["diameter_avg_3"] = result["diameter_max_km"].rolling(3, min_periods=1).mean()
    return result

def find_outliers(frame, column="diameter_max_km"):
    clean = frame.dropna(subset=[column])
    if clean.empty:
        return clean.copy()
    q1, q3 = clean[column].quantile([.25, .75])
    iqr = q3-q1
    return clean[(clean[column] < q1-1.5*iqr) | (clean[column] > q3+1.5*iqr)]

def create_charts(frame, output_dir):
    out = Path(output_dir); out.mkdir(parents=True, exist_ok=True)
    data = analyze(frame)
    paths = []
    specs = [
      ("event_date", "Количество записей о сближениях", "asteroid_events.png"),
      ("diameter_max_km", "Максимальный диаметр астероидов (км)", "asteroid_diameters.png"),
      ("miss_distance_km", "Расстояние сближения с Землёй (км)", "miss_distances.png")
    ]
    for column,title,filename in specs:
        fig,ax=plt.subplots(figsize=(9,5))
        if not data.empty and column in data:
            valid=data.dropna(subset=[column])
            if column=="event_date":
                counts=valid.groupby(valid[column].dt.date).size()
                ax.bar([str(x) for x in counts.index],counts.values)
                ax.tick_params(axis="x",rotation=35)
            else:
                ax.hist(valid[column],bins=10)
        ax.set(title=title); ax.grid(True,alpha=.25); fig.tight_layout()
        path=out/filename; fig.savefig(path); plt.close(fig); paths.append(path)
    return paths

def summary(frame):
    if frame.empty:
        return "Данных пока нет. Выполните команду update."
    hazardous = int(frame["flag"].fillna(0).sum()) if "flag" in frame else 0
    return (f"Всего записей: {len(frame)}\\n"
            f"Потенциально опасных астероидов: {hazardous}\\n"
            f"Выбросов по диаметру: {len(find_outliers(frame))}")
