import json
from pathlib import Path
from typing import Any

CATALOG_PATH = Path("data/shl_product_catalog.json")


def load_catalog() -> list[dict[str, Any]]:
    if not CATALOG_PATH.exists():
        raise FileNotFoundError(
            "Catalog file not found. Run: python scripts/download_catalog.py"
        )

    with open(CATALOG_PATH, "r", encoding="utf-8") as f:
        catalog = json.load(f)

    return [normalize_item(item) for item in catalog if item.get("status") == "ok"]


def normalize_item(item: dict[str, Any]) -> dict[str, Any]:
    name = clean_text(item.get("name", ""))
    url = item.get("link", "")
    description = clean_text(item.get("description", ""))

    job_levels = item.get("job_levels", []) or []
    languages = item.get("languages", []) or []
    keys = item.get("keys", []) or []

    test_type = infer_test_type(keys)

    searchable_text = " ".join(
        [
            name,
            description,
            " ".join(job_levels),
            " ".join(languages),
            " ".join(keys),
            f"remote {item.get('remote', '')}",
            f"adaptive {item.get('adaptive', '')}",
            f"duration {item.get('duration', '')}",
        ]
    )

    return {
        "entity_id": item.get("entity_id", ""),
        "name": name,
        "url": url,
        "test_type": test_type,
        "description": description,
        "job_levels": job_levels,
        "languages": languages,
        "duration": item.get("duration", ""),
        "remote": item.get("remote", ""),
        "adaptive": item.get("adaptive", ""),
        "keys": keys,
        "searchable_text": clean_text(searchable_text),
    }


def clean_text(text: str) -> str:
    return " ".join(str(text).split())


def infer_test_type(keys: list[str]) -> str:
    joined = " ".join(keys).lower()

    if "knowledge" in joined or "skills" in joined or "simulation" in joined:
        return "K"
    if "personality" in joined or "behavior" in joined or "competencies" in joined:
        return "P"
    if "ability" in joined or "aptitude" in joined or "cognitive" in joined:
        return "A"
    if "situational" in joined or "biodata" in joined:
        return "S"

    return "Other"
