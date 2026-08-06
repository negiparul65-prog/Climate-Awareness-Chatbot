"""
Rule-based climate FAQ knowledge base.

The chatbot uses this module while IBM Granite is temporarily removed. It gives
deterministic, beginner-friendly answers for common climate and SDG 13 topics.
"""

from __future__ import annotations

from dataclasses import dataclass
from difflib import SequenceMatcher


@dataclass(frozen=True)
class FAQEntry:
    question: str
    answer: str
    keywords: tuple[str, ...]


FAQ_KNOWLEDGE_BASE: tuple[FAQEntry, ...] = (
    FAQEntry(
        question="What is climate change?",
        answer=(
            "Climate change means long-term shifts in temperature, rainfall, sea levels, "
            "and weather patterns. The current rapid warming is mainly caused by human "
            "activities such as burning coal, oil, and gas, cutting forests, and producing "
            "high levels of greenhouse gases."
        ),
        keywords=("climate change", "global warming", "warming", "temperature"),
    ),
    FAQEntry(
        question="What is SDG 13?",
        answer=(
            "SDG 13 is the United Nations Sustainable Development Goal for Climate Action. "
            "It focuses on reducing greenhouse gas emissions, improving climate resilience, "
            "strengthening climate education, and helping communities prepare for climate risks."
        ),
        keywords=("sdg 13", "climate action", "sustainable development goal"),
    ),
    FAQEntry(
        question="How can students reduce their carbon footprint?",
        answer=(
            "Students can reduce their carbon footprint by using public transport or cycling, "
            "saving electricity, avoiding food waste, carrying reusable bottles and bags, "
            "choosing more plant-rich meals, and repairing or reusing items before buying new ones."
        ),
        keywords=("student", "students", "carbon footprint", "reduce footprint"),
    ),
    FAQEntry(
        question="Why is renewable energy important?",
        answer=(
            "Renewable energy from solar, wind, hydro, and other clean sources helps reduce "
            "dependence on fossil fuels. This lowers greenhouse gas emissions, improves air "
            "quality, and supports a more sustainable energy system."
        ),
        keywords=("renewable", "solar", "wind", "clean energy", "energy"),
    ),
    FAQEntry(
        question="What are greenhouse gases?",
        answer=(
            "Greenhouse gases trap heat in the atmosphere. Important examples include carbon "
            "dioxide, methane, and nitrous oxide. They are natural, but human activity has "
            "increased their concentration and intensified global warming."
        ),
        keywords=("greenhouse", "co2", "carbon dioxide", "methane", "emissions"),
    ),
    FAQEntry(
        question="How does transport affect climate change?",
        answer=(
            "Transport affects climate change when vehicles burn petrol, diesel, or jet fuel. "
            "Walking, cycling, public transport, carpooling, and electric mobility can reduce "
            "transport emissions, especially for frequent short trips."
        ),
        keywords=("transport", "vehicle", "car", "bus", "train", "flight", "travel"),
    ),
    FAQEntry(
        question="How does food choice affect climate change?",
        answer=(
            "Food choices matter because farming, packaging, transport, refrigeration, and food "
            "waste all create emissions. Eating more plant-based meals, buying seasonal food, "
            "and reducing waste can lower a person's climate impact."
        ),
        keywords=("food", "diet", "meat", "vegetarian", "plant", "waste"),
    ),
    FAQEntry(
        question="What can communities do for climate action?",
        answer=(
            "Communities can plant and protect trees, improve waste segregation, save water, "
            "prepare for heatwaves and floods, support clean energy, and run awareness programs "
            "that help people make sustainable choices."
        ),
        keywords=("community", "communities", "local", "resilience", "adaptation"),
    ),
)


def _normalize(text: str) -> str:
    return " ".join(text.lower().strip().split())


def _keyword_score(query: str, entry: FAQEntry) -> int:
    return sum(1 for keyword in entry.keywords if keyword in query)


def find_best_faq(user_query: str) -> tuple[FAQEntry | None, float]:
    """Find the best FAQ answer using keyword and fuzzy matching."""
    query = _normalize(user_query)
    if not query:
        return None, 0.0

    best_entry: FAQEntry | None = None
    best_score = 0.0

    for entry in FAQ_KNOWLEDGE_BASE:
        keyword_score = _keyword_score(query, entry)
        fuzzy_score = SequenceMatcher(None, query, _normalize(entry.question)).ratio()
        combined_score = keyword_score + fuzzy_score

        if combined_score > best_score:
            best_score = combined_score
            best_entry = entry

    return best_entry, best_score


def generate_rule_based_response(user_query: str) -> str:
    """Generate a local climate response without any external AI dependency."""
    entry, score = find_best_faq(user_query)

    if entry and score >= 0.55:
        return (
            f"**{entry.question}**\n\n"
            f"{entry.answer}\n\n"
            "**Sustainable action:** Start with one small habit you can repeat daily, "
            "then track how it reduces energy use, waste, or travel emissions."
        )

    return (
        "I can help with climate change, SDG 13, renewable energy, carbon footprints, "
        "transport, food choices, and sustainability actions.\n\n"
        "Try asking something like: **How can students reduce their carbon footprint?** "
        "or **Why is renewable energy important?**"
    )


def get_faq_questions() -> list[str]:
    """Return the available FAQ questions for display in the UI."""
    return [entry.question for entry in FAQ_KNOWLEDGE_BASE]
