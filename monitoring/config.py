import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def load_config(path=None):
    config_path = Path(path) if path else ROOT / "config.json"
    return json.loads(config_path.read_text(encoding="utf-8"))
