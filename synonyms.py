import json
from pathlib import Path

SYNONYMS_PATH = Path(__file__).parent / "synonyms.json"


def _key(text):
    return " ".join(text.lower().split())


def load_synonyms(path=SYNONYMS_PATH):
    with open(path, "r", encoding="utf-8") as f:
        return {_key(variant): canonical for variant, canonical in json.load(f).items()}


SYNONYMS = load_synonyms()


def canonicalize(name):
    """Return the canonical form of a skill, matching only the whole name."""
    return SYNONYMS.get(_key(name), name.strip())
