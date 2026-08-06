from src.rag_pipeline import create_vector_store


def main() -> None:
    """Build or rebuild the local FAISS vector database."""
    create_vector_store(force_rebuild=True)
    print("FAISS vector store created successfully in data/vector_store.")


if __name__ == "__main__":
    main()
