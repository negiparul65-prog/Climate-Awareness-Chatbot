import streamlit as st

from src.entity_extraction import extract_entities
from src.summarizer import (
    climate_action_recommendations,
    extract_key_points,
    extract_pdf_text,
    summarize_text,
)


st.set_page_config(
    page_title="Document Summarizer",
    page_icon=":page_facing_up:",
    layout="wide",
)


st.title("Climate Document Summarizer")
st.write(
    "Upload a climate-related PDF and generate a local extractive summary without external AI services."
)

uploaded_file = st.file_uploader(
    "Upload a PDF document",
    type=["pdf"],
    help="Upload climate reports, SDG notes, sustainability papers, or environmental policy documents.",
)

summary_style = st.radio(
    "Choose summary style",
    ["Short summary", "Key points", "Action recommendations"],
    horizontal=True,
)

if uploaded_file is not None:
    st.success(f"Uploaded: {uploaded_file.name}")

    col1, col2, col3 = st.columns(3)
    col1.metric("File type", "PDF")
    col2.metric("File size", f"{uploaded_file.size / 1024:.1f} KB")
    col3.metric("Summarizer", "Extractive")

    st.divider()

    if st.button("Generate summary", use_container_width=True):
        with st.spinner("Extracting text and summarizing locally..."):
            try:
                text = extract_pdf_text(uploaded_file)
            except Exception as exc:
                st.error(f"Could not read the PDF file: {exc}")
                st.stop()

            st.subheader(summary_style)

            if summary_style == "Short summary":
                st.write(summarize_text(text, max_sentences=5))
            elif summary_style == "Key points":
                for point in extract_key_points(text, limit=5):
                    st.markdown(f"- {point}")
            else:
                for recommendation in climate_action_recommendations(text):
                    st.success(recommendation)

            entities = extract_entities(text[:5000])
            if entities:
                st.subheader("Extracted Entities")
                st.dataframe(entities, use_container_width=True, hide_index=True)

            st.info(
                "This page now works locally. You can later replace the extractive summary "
                "with IBM Granite or RAG-based summarization."
            )
else:
    st.info("Upload a PDF to begin.")

st.divider()
st.subheader("Current Local Summarization Flow")
st.markdown(
    """
    1. Extract text from the uploaded PDF using `pypdf`.
    2. Split the document into readable sentences.
    3. Score sentences using word frequency.
    4. Display the strongest summary sentences or key points.
    5. Extract climate entities and suggest SDG 13 action points.
    """
)
