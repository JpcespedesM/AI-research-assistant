"""Heuristic detection of Spanish skill names.

Deliberately independent from synonyms.json, so it also catches phrases that
are not mapped. It can miss single Spanish words that have no accent, typical
suffix or entry in SPANISH_WORDS, so treat the count as a lower bound.
"""
import re

SPANISH_CHARS = re.compile(r"[áéíóúñ¿¡]")

SPANISH_SUFFIXES = ("cion", "ciones", "siones", "miento", "mientos", "dad", "dades", "azgo")

SPANISH_WORDS = {
    # function words that are unlikely in English skill names
    "de", "del", "el", "la", "los", "las", "en", "y", "con", "para", "por", "sin", "sobre",
    # common vocabulary in job offers
    "datos", "bases", "pruebas", "equipo", "trabajo", "procesos", "incidencias",
    "desarrollo", "manejo", "nube", "redes", "aprendizaje", "conocimiento",
    "herramientas", "arquitectura", "seguridad",
}


def is_spanish(text):
    lowered = text.lower()
    if SPANISH_CHARS.search(lowered):
        return True
    return any(
        word in SPANISH_WORDS or (len(word) > 5 and word.endswith(SPANISH_SUFFIXES))
        for word in re.findall(r"[a-z]+", lowered)
    )


def spanish_metrics(skill_names):
    spanish = [name for name in skill_names if is_spanish(name)]
    return {"count": len(spanish), "total": len(skill_names), "skills": spanish}
