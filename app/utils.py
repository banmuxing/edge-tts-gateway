import json
import os
import time
from pathlib import Path


def normalize_edge_parameter(value: str | int | float | None, default: str, suffix: str) -> str:
    if value is None or str(value).strip() == "":
        return default
    value = str(value).strip()
    if value.endswith(suffix) and value[:1] in {"+", "-"}:
        return value
    if value.endswith(suffix):
        return "+" + value
    if value in {"0", "0.0"}:
        return "+0" + suffix
    if value[0] not in {"+", "-"}:
        value = "+" + value
    return value + suffix


def load_json(path: str):
    try:
        with open(path, "r", encoding="utf-8") as file:
            return json.load(file)
    except (OSError, json.JSONDecodeError):
        return None


def save_json(path: str, data) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_suffix(target.suffix + ".tmp")
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    temporary.replace(target)


def cache_is_fresh(path: str, ttl: int) -> bool:
    try:
        return time.time() - os.path.getmtime(path) < ttl
    except OSError:
        return False
