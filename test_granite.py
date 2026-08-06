from src.granite_client import GraniteClientError, generate_response


def main() -> None:
    """Test IBM Granite response generation with a sample climate question."""
    question = "What are three simple ways students can reduce their carbon footprint?"

    try:
        response = generate_response(question)
    except GraniteClientError as exc:
        print(f"Granite client error: {exc}")
    except Exception as exc:
        print(f"Unexpected error: {exc}")
    else:
        print("Question:")
        print(question)
        print("\nIBM Granite Response:")
        print(response)


if __name__ == "__main__":
    main()
