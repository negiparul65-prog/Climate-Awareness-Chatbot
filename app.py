import streamlit as st


st.set_page_config(
    page_title="Climate Awareness Chatbot",
    page_icon=":seedling:",
    layout="wide",
    initial_sidebar_state="expanded",
)


st.markdown(
    """
    <style>
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1100px;
    }
    .hero {
        padding: 2rem;
        border-radius: 0.75rem;
        background: linear-gradient(135deg, #0f766e 0%, #166534 55%, #365314 100%);
        color: white;
        margin-bottom: 1.5rem;
    }
    .hero h1 {
        margin-bottom: 0.5rem;
        font-size: 2.4rem;
        line-height: 1.15;
    }
    .hero p {
        font-size: 1.05rem;
        opacity: 0.95;
        margin-bottom: 0;
    }
    .info-card {
        padding: 1.25rem;
        border: 1px solid #d8e3dc;
        border-radius: 0.5rem;
        background: #ffffff;
        min-height: 160px;
    }
    .info-card h3 {
        margin-top: 0;
        color: #14532d;
    }
    .metric-strip {
        padding: 1rem;
        border-radius: 0.5rem;
        background: #f0fdf4;
        border: 1px solid #bbf7d0;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


st.sidebar.success("Select a page above to start.")

st.markdown(
    """
    <div class="hero">
        <h1>Climate Awareness Chatbot</h1>
        <p>
            A Streamlit prototype using local RAG climate knowledge, FAQ fallback
            responses, entity extraction, document summarization, and carbon
            footprint estimation for sustainable decision support.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.subheader("Project Focus")
st.write(
    """
    This project supports **SDG 13: Climate Action** by helping users learn about
    climate change, understand their environmental impact, and make more sustainable
    decisions in daily life.
    """
)

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown(
        """
        <div class="info-card">
            <h3>Climate Chatbot</h3>
            <p>
                Ask climate-related questions and receive beginner-friendly answers
                from local RAG retrieval with a climate FAQ fallback.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col2:
    st.markdown(
        """
        <div class="info-card">
            <h3>Carbon Calculator</h3>
            <p>
                Estimate emissions from electricity, transport, flights, and diet.
                The page also gives practical recommendations to reduce impact.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col3:
    st.markdown(
        """
        <div class="info-card">
            <h3>Document Summarizer</h3>
            <p>
                Upload a climate PDF and generate a local extractive summary with
                key points and climate action recommendations.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.divider()

left, right = st.columns([1.2, 1])

with left:
    st.subheader("How to Navigate")
    st.markdown(
        """
        1. Open **Climate Chatbot** to ask climate and sustainability questions.
        2. Open **Carbon Footprint Calculator** to estimate your monthly emissions.
        3. Open **Document Summarizer** to upload climate documents and summarize them locally.
        """
    )

with right:
    st.markdown(
        """
        <div class="metric-strip">
            <strong>Core Technologies</strong><br>
            Python - Streamlit - LangChain - FAISS - Sentence Transformers -
            spaCy entity extraction - Extractive summarization
        </div>
        """,
        unsafe_allow_html=True,
    )

st.info(
    "IBM Granite is temporarily removed. The app now runs locally with RAG-based "
    "climate responses, FAQ fallback answers, and extractive document summarization."
)
