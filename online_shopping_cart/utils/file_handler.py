import csv
import json
from pathlib import Path


def load_json(path):
    file_path = Path(path)
    try:
        if not file_path.exists():
            file_path.parent.mkdir(parents=True, exist_ok=True)
            file_path.write_text("[]", encoding="utf-8")
            return []
        text = file_path.read_text(encoding="utf-8")
        if not text.strip():
            return []
        data = json.loads(text)
        if not isinstance(data, list):
            raise ValueError("JSON root must be a list")
        return data
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in {file_path.name}: {exc}") from exc
    except (OSError, PermissionError) as exc:
        raise PermissionError(f"Unable to read {file_path}: {exc}") from exc


def save_json(path, data):
    file_path = Path(path)
    try:
        file_path.parent.mkdir(parents=True, exist_ok=True)
        temp_path = file_path.with_suffix(file_path.suffix + ".tmp")
        temp_path.write_text(json.dumps(data, indent=4, ensure_ascii=False), encoding="utf-8")
        temp_path.replace(file_path)
        return True
    except (OSError, PermissionError) as exc:
        raise PermissionError(f"Unable to save {file_path}: {exc}") from exc


def load_csv(path):
    file_path = Path(path)
    if not file_path.exists():
        return []
    try:
        with file_path.open("r", encoding="utf-8", newline="") as file:
            return list(csv.DictReader(file))
    except (OSError, PermissionError) as exc:
        raise PermissionError(f"Unable to read {file_path}: {exc}") from exc


def save_csv(path, fieldnames, rows):
    file_path = Path(path)
    try:
        file_path.parent.mkdir(parents=True, exist_ok=True)
        with file_path.open("w", encoding="utf-8", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
        return True
    except (OSError, PermissionError) as exc:
        raise PermissionError(f"Unable to save {file_path}: {exc}") from exc

