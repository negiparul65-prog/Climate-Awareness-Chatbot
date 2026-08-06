"""
Extractive summarization for uploaded climate documents.

This module avoids external AI dependencies. It extracts PDF text with pypdf,
scores sentences using word frequency, and returns the highest-scoring sentences.
"""

from __future__ import annotations

from collections import Counter
import re
import string
from typing import BinaryIO

from pypdf import PdfReader


STOPWORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "by",
    "for",
    "from",
    "has",
    "have",
    "in",
    "is",
    "it",
    "of",
    "on",
    "or",
    "that",
    "the",
    "this",
    "to",
    "was",
    "were",
    "with",
}


def extract_pdf_text(uploaded_file: BinaryIO) -> str:
    """Extract text from a PDF file-like object."""
    reader = PdfReader(uploaded_file)
    pages = []

    for page in reader.pages:
        pages.append(page.extract_text() or "")

    return "\n".join(pages).strip()


def _split_sentences(text: str) -> list[str]:
    cleaned_text = re.sub(r"\s+", " ", text).strip()
    if not cleaned_text:
        return []

    sentences = re.split(r"(?<=[.!?])\s+", cleaned_text)
    return [sentence.strip() for sentence in sentences if len(sentence.strip()) > 30]


def _tokenize(text: str) -> list[str]:
    translator = str.maketrans("", "", string.punctuation)
    words = text.lower().translate(translator).split()
    return [word for word in words if word not in STOPWORDS and len(word) > 2]


def summarize_text(text: str, max_sentences: int = 5) -> str:
    """Create an extractive summary from plain text."""
    sentences = _split_sentences(text)
    if not sentences:
        return "No readable text was found for summarization."

    word_frequencies = Counter(_tokenize(text))
    if not word_frequencies:
        return "The document text was extracted, but it did not contain enough meaningful words to summarize."

    scored_sentences = []
    for index, sentence in enumerate(sentences):
        words = _tokenize(sentence)
        if not words:
            continue
        score = sum(word_frequencies[word] for word in words) / len(words)
        scored_sentences.append((score, index, sentence))

    top_sentences = sorted(scored_sentences, reverse=True)[:max_sentences]
    ordered_sentences = [sentence for _, _, sentence in sorted(top_sentences, key=lambda item: item[1])]
    return " ".join(ordered_sentences)


def extract_key_points(text: str, limit: int = 5) -> list[str]:
    """Return short key points from the strongest summary sentences."""
    summary = summarize_text(text, max_sentences=limit)
    if summary.startswith("No readable") or summary.startswith("The document"):
        return [summary]

    return _split_sentences(summary)[:limit]


def climate_action_recommendations(text: str) -> list[str]:
    """Generate simple document-aware sustainability recommendations."""
    lower_text = text.lower()
    recommendations = []

    if "energy" in lower_text or "electricity" in lower_text:
        recommendations.append("Improve energy efficiency and increase renewable energy use where possible.")
    if "transport" in lower_text or "vehicle" in lower_text:
        recommendations.append("Prioritize public transport, low-emission mobility, and reduced unnecessary travel.")
    if "waste" in lower_text or "recycle" in lower_text:
        recommendations.append("Reduce waste through reuse, recycling, composting, and better material choices.")
    if "water" in lower_text or "drought" in lower_text:
        recommendations.append("Conserve water and prepare local plans for drought or water stress.")
    if "flood" in lower_text or "heat" in lower_text:
        recommendations.append("Strengthen climate resilience plans for heatwaves, floods, and extreme weather.")

    if not recommendations:
        recommendations.append("Use the document insights to choose one measurable climate action for your school, home, or community.")

    return recommendations
