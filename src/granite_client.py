"""
Temporary local response client.

IBM Granite is intentionally removed for now. This file keeps the same public
function name, generate_response(user_query), so the rest of the app can keep
working and can later be switched back to IBM Granite with minimal changes.
"""

from __future__ import annotations

from src.rag_pipeline import generate_rag_response


class GraniteClientError(Exception):
    """Compatibility error class for older test code and imports."""


def generate_response(user_query: str) -> str:
    """Generate a local RAG climate response."""
    if not user_query or not user_query.strip():
        raise GraniteClientError("User query cannot be empty.")

    return generate_rag_response(user_query)
