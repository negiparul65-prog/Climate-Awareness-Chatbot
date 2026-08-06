"""
Entity extraction for climate chatbot queries.

The module prefers spaCy when the language model is installed. If it is not
available, it falls back to a small rule-based extractor so the app still works.
"""

from __future__ import annotations

from functools import lru_cache
import re


CLIMATE_TOPICS = {
    "carbon footprint": "Climate Topic",
    "climate change": "Climate Topic",
    "global warming": "Climate Topic",
    "renewable energy": "Climate Topic",
    "solar energy": "Climate Topic",
    "wind energy": "Climate Topic",
    "greenhouse gases": "Climate Topic",
    "recycling": "Climate Topic",
    "deforestation": "Climate Topic",
    "sdg 13": "Climate Topic",
}

SECTORS = {
    "transport": "Sector",
    "electricity": "Sector",
    "energy": "Sector",
    "agriculture": "Sector",
    "food": "Sector",
    "waste": "Sector",
    "industry": "Sector",
    "water": "Sector",
}

ACTIVITIES = {
    "drive": "Activity",
    "driving": "Activity",
    "fly": "Activity",
    "flight": "Activity",
    "cycling": "Activity",
    "walking": "Activity",
    "recycle": "Activity",
    "reuse": "Activity",
    "save electricity": "Activity",
}


@lru_cache(maxsize=1)
def _load_spacy_model():
    """Load spaCy only once; return None if it is not installed or configured."""
    try:
        import spacy

        return spacy.load("en_core_web_sm")
    except Exception:
        return None


def _add_keyword_entities(text: str, entities: list[dict[str, str]]) -> None:
    lower_text = text.lower()

    for source in (CLIMATE_TOPICS, SECTORS, ACTIVITIES):
        for phrase, label in source.items():
            if phrase in lower_text:
                entities.append({"text": phrase, "label": label})


def extract_entities(text: str) -> list[dict[str, str]]:
    """
    Extract people, places, dates, climate topics, sectors, and activities.

    Returns a list of dictionaries so Streamlit can display the result easily.
    """
    if not text or not text.strip():
        return []

    entities: list[dict[str, str]] = []
    nlp = _load_spacy_model()

    if nlp is not None:
        doc = nlp(text)
        for ent in doc.ents:
            if ent.label_ in {"GPE", "LOC", "ORG", "DATE", "MONEY", "PERCENT", "QUANTITY"}:
                entities.append({"text": ent.text, "label": ent.label_})

    _add_keyword_entities(text, entities)

    for match in re.finditer(r"\b\d+(?:\.\d+)?\s?(?:km|kwh|kg|tons?|flights?)\b", text, re.IGNORECASE):
        entities.append({"text": match.group(0), "label": "Quantity"})

    seen = set()
    unique_entities = []
    for entity in entities:
        key = (entity["text"].lower(), entity["label"])
        if key not in seen:
            seen.add(key)
            unique_entities.append(entity)

    return unique_entities
