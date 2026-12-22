from __future__ import annotations
import json
import logging
import time
from pathlib import Path
import requests
import pandas as pd
from io import StringIO
LOG = logging.getLogger(__name__)
class DataSourceError(RuntimeError):
    """Ошибка внешнего источника данных."""

def request_json(url: str, cache_path: Path, timeout: int = 20,
                 retries: int = 3, cache_hours: int = 12):
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    if cache_path.exists() and time.time() - cache_path.stat().st_mtime < cache_hours * 3600:
        try:
            return json.loads(cache_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            LOG.warning("Повреждён кэш JSON")
    last_error = None
    for attempt in range(1, retries + 1):
        try:
            response = requests.get(url, timeout=timeout)
            response.raise_for_status()
            payload = response.json()
            cache_path.write_text(json.dumps(payload), encoding="utf-8")
            return payload
        except (requests.RequestException, ValueError, OSError) as exc:
            last_error = exc
            LOG.warning("NASA: попытка %s/%s: %s", attempt, retries, exc)
            if attempt < retries:
                time.sleep(min(attempt, 2))
    raise DataSourceError(f"NASA API недоступен: {last_error}")

def nasa_asteroids(api_key: str, cache_dir: Path, days_ahead: int = 7,
                   timeout: int = 20, retries: int = 3, cache_hours: int = 12):
    from datetime import date, timedelta
    start = date.today()
    end = start + timedelta(days=days_ahead - 1)
    url = ("https://api.nasa.gov/neo/rest/v1/feed"
           f"?start_date={start.isoformat()}&end_date={end.isoformat()}&api_key={api_key}")
    payload = request_json(url, cache_dir / f"neo_{start.isoformat()}_{days_ahead}.json",
                           timeout, retries, cache_hours)
    if "near_earth_objects" not in payload:
        raise DataSourceError("Неожиданный формат NASA API: нет near_earth_objects")
    rows = []
    for day, asteroids in payload["near_earth_objects"].items():
        for item in asteroids:
            diameter = item.get("estimated_diameter", {}).get("kilometers", {})
            close = item.get("close_approach_data", [{}])[0]
            rows.append({
                "object_type": "asteroid",
                "record_key": item.get("id"),
                "event_date": day,
                "name": item.get("name", "Unknown"),
                "diameter_min_km": diameter.get("estimated_diameter_min"),
                "diameter_max_km": diameter.get("estimated_diameter_max"),
                "miss_distance_km": float(close.get("miss_distance", {}).get("kilometers", 0) or 0),
                "relative_velocity_kmh": float(close.get("relative_velocity", {}).get("kilometers_per_hour", 0) or 0),
                "potentially_hazardous": int(bool(item.get("is_potentially_hazardous_asteroid")))
            })
    return rows

def launch_table(url: str, cache_dir: Path, timeout: int = 20,
                 retries: int = 3, cache_hours: int = 12):
    cache = cache_dir / "space_launches.html"
    cache.parent.mkdir(parents=True, exist_ok=True)
    html = None
    if cache.exists() and time.time() - cache.stat().st_mtime < cache_hours * 3600:
        html = cache.read_text(encoding="utf-8")
    if html is None:
        last_error = None
        for attempt in range(1, retries + 1):
            try:
                response = requests.get(url, timeout=timeout,
                    headers={"User-Agent": "EducationalSpaceMonitor/1.0"})
                response.raise_for_status()
                html = response.text
                cache.write_text(html, encoding="utf-8")
                break
            except (requests.RequestException, OSError) as exc:
                last_error = exc
                LOG.warning("HTML: попытка %s/%s: %s", attempt, retries, exc)
                if attempt < retries:
                    time.sleep(min(attempt, 2))
        if html is None:
            raise DataSourceError(f"Не удалось получить HTML: {last_error}")
    try:
        tables = pd.read_html(StringIO(html))
    except (ValueError, ImportError) as exc:
        raise DataSourceError(f"Не удалось прочитать таблицы HTML: {exc}") from exc
    if not tables:
        raise DataSourceError("На странице не найдены HTML-таблицы")
    frame = max(tables, key=len).copy()
    frame.columns = [str(c).strip().replace("\\n", " ") for c in frame.columns]
    return frame 