from datasets import load_dataset
import json
from pathlib import Path
from typing import Any

TEXT_KEYS = ("text", "texte", "content", "decision", "body", "full_text", "document")
TITLE_KEYS = ("title", "titre", "name", "nom")
ID_KEYS = ("id", "case_id", "numero", "decision_id", "reference")

def _first(record: dict, keys, default=None):
    for key in keys:
        value = record.get(key)
        if value not in (None, ""):
            return value
    return default

def normalize_record(record: dict, index: int) -> dict:
    text = _first(record, TEXT_KEYS)
    if text is None:
        # Keep structured records usable even if the dataset schema differs.
        text = "\n".join(f"{k}: {v}" for k, v in record.items() if v not in (None, ""))
    case_id = str(_first(record, ID_KEYS, f"case_{index}"))
    title = str(_first(record, TITLE_KEYS, case_id))
    metadata = {k: v for k, v in record.items() if k not in TEXT_KEYS}
    return {"case_id": case_id, "title": title, "text": str(text), "metadata": metadata}

def load_cases(local_jsonl: str | None = None, limit: int | None = None) -> list[dict]:
    if local_jsonl and Path(local_jsonl).exists():
        rows = []
        with open(local_jsonl, encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    rows.append(json.loads(line))
    else:
        ds = load_dataset("antoinejeannot/jurisprudence", split="train")
        rows = [dict(x) for x in ds]
    if limit:
        rows = rows[:limit]
    return [normalize_record(row, i) for i, row in enumerate(rows)]
