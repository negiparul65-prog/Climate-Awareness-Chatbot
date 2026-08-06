from __future__ import annotations

from pathlib import Path
import re
import string
from typing import Any

from langchain.schema import Document
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

from src.climate_faq import generate_rule_based_response


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
VECTOR_STORE_DIR = PROJECT_ROOT / "data" / "vector_store"
EMBEDDING_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


class RAGPipelineError(Exception):
    """Raised when the RAG pipeline cannot complete an operation."""


def get_embeddings() -> HuggingFaceEmbeddings:
    """Create Sentence Transformers embeddings for FAISS."""
    try:
        return HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL_NAME)
    except Exception as exc:
        raise RAGPipelineError(
            "Unable to load Sentence Transformers embeddings. "
            "Install requirements and check your local model/download setup."
        ) from exc


def load_climate_documents(raw_data_dir: Path | None = None) -> list[Document]:
    """Load .txt, .md, and .pdf climate documents from data/raw."""
    source_dir = raw_data_dir or RAW_DATA_DIR
    source_dir.mkdir(parents=True, exist_ok=True)

    documents: list[Document] = []

    for file_path in sorted(source_dir.rglob("*")):
        if not file_path.is_file():
            continue

        suffix = file_path.suffix.lower()

        try:
            if suffix in {".txt", ".md"}:
                loader = TextLoader(str(file_path), encoding="utf-8")
                documents.extend(loader.load())
            elif suffix == ".pdf":
                loader = PyPDFLoader(str(file_path))
                documents.extend(loader.load())
        except Exception as exc:
            raise RAGPipelineError(f"Failed to load document: {file_path}") from exc

    return documents


def split_documents(documents: list[Document]) -> list[Document]:
    """Split loaded documents into smaller chunks for retrieval."""
    if not documents:
        return []

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=700,
        chunk_overlap=120,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    return text_splitter.split_documents(documents)


def create_vector_store(force_rebuild: bool = False) -> FAISS:
    """
    Create or load the FAISS vector store.

    The vector store is saved to data/vector_store. If it already exists and
    force_rebuild is False, the saved index is loaded.
    """
    VECTOR_STORE_DIR.mkdir(parents=True, exist_ok=True)
    index_file = VECTOR_STORE_DIR / "index.faiss"
    embeddings = get_embeddings()

    if index_file.exists() and not force_rebuild:
        try:
            return FAISS.load_local(
                folder_path=str(VECTOR_STORE_DIR),
                embeddings=embeddings,
                allow_dangerous_deserialization=True,
            )
        except Exception as exc:
            raise RAGPipelineError("Failed to load existing FAISS vector store.") from exc

    documents = load_climate_documents()
    if not documents:
        raise RAGPipelineError(
            "No climate documents found. Add .txt, .md, or .pdf files to data/raw."
        )

    chunks = split_documents(documents)
    if not chunks:
        raise RAGPipelineError("Documents were loaded, but no text chunks were created.")

    try:
        vector_store = FAISS.from_documents(chunks, embeddings)
        vector_store.save_local(str(VECTOR_STORE_DIR))
        return vector_store
    except Exception as exc:
        raise RAGPipelineError("Failed to create or save FAISS vector store.") from exc


def retrieve_relevant_chunks(user_query: str, top_k: int = 4) -> list[Document]:
    """Retrieve top relevant document chunks for a user query."""
    if not user_query or not user_query.strip():
        return []

    if top_k < 1:
        top_k = 1

    try:
        vector_store = create_vector_store(force_rebuild=False)
        return vector_store.similarity_search(user_query, k=top_k)
    except Exception as exc:
        raise RAGPipelineError("Failed to retrieve relevant chunks from FAISS.") from exc


def _clean_text(text: str) -> str:
    """Normalize whitespace in retrieved text."""
    return re.sub(r"\s+", " ", text).strip()


def _split_sentences(text: str) -> list[str]:
    """Split text into simple sentence-like units."""
    cleaned_text = _clean_text(text)
    if not cleaned_text:
        return []

    return [
        sentence.strip()
        for sentence in re.split(r"(?<=[.!?])\s+", cleaned_text)
        if len(sentence.strip()) > 20
    ]


def _important_query_words(user_query: str) -> set[str]:
    """Extract useful query words for lightweight sentence scoring."""
    stopwords = {
        "a",
        "an",
        "and",
        "are",
        "can",
        "for",
        "from",
        "give",
        "how",
        "is",
        "me",
        "of",
        "or",
        "the",
        "their",
        "three",
        "to",
        "ways",
        "what",
        "why",
        "with",
    }
    translator = str.maketrans("", "", string.punctuation)
    words = user_query.lower().translate(translator).split()
    return {word for word in words if len(word) > 2 and word not in stopwords}


def _score_sentence(sentence: str, query_words: set[str]) -> int:
    """Score a sentence by overlap with important query words."""
    translator = str.maketrans("", "", string.punctuation)
    sentence_words = set(sentence.lower().translate(translator).split())
    return len(query_words.intersection(sentence_words))


def _format_sources(chunks: list[Document]) -> str:
    """Create a short source list from retrieved chunks."""
    source_labels: list[str] = []

    for chunk in chunks:
        metadata: dict[str, Any] = dict(chunk.metadata or {})
        source_path = Path(str(metadata.get("source", "Unknown source")))
        source_name = source_path.name
        page_number = metadata.get("page")

        if isinstance(page_number, int):
            label = f"{source_name}, page {page_number + 1}"
        else:
            label = source_name

        if label not in source_labels:
            source_labels.append(label)

    if not source_labels:
        return ""

    formatted_sources = "\n".join(f"- {label}" for label in source_labels[:4])
    return f"\n\n**Retrieved sources:**\n{formatted_sources}"


def generate_answer_from_context(user_query: str, chunks: list[Document]) -> str:
    """Generate a local answer using the retrieved document chunks."""
    if not chunks:
        return generate_rule_based_response(user_query)

    context = " ".join(_clean_text(chunk.page_content) for chunk in chunks)
    sentences = _split_sentences(context)

    if not sentences:
        return generate_rule_based_response(user_query)

    query_words = _important_query_words(user_query)
    scored_sentences: list[tuple[int, int, str]] = []

    for index, sentence in enumerate(sentences):
        score = _score_sentence(sentence, query_words)
        if score > 0:
            scored_sentences.append((score, index, sentence))

    if scored_sentences:
        top_sentences = sorted(scored_sentences, key=lambda item: item[0], reverse=True)[:4]
        selected_sentences = [
            sentence for _, _, sentence in sorted(top_sentences, key=lambda item: item[1])
        ]
        answer = " ".join(selected_sentences)
    else:
        answer = " ".join(sentences[:4])

    return (
        f"{answer}\n\n"
        "**Sustainable action:** Choose one practical step from this answer and track it for a week."
    )


def generate_rag_response(user_query: str, top_k: int = 4) -> str:
    """
    Retrieve relevant climate chunks and generate a local RAG response.

    If the vector store is unavailable, the function falls back to the climate
    FAQ response so the chatbot remains usable.
    """
    if not user_query or not user_query.strip():
        return "Please enter a climate-related question."

    try:
        chunks = retrieve_relevant_chunks(user_query=user_query, top_k=top_k)
        answer = generate_answer_from_context(user_query=user_query, chunks=chunks)
        return answer + _format_sources(chunks)
    except RAGPipelineError:
        return generate_rule_based_response(user_query)