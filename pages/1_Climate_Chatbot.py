import streamlit as st

from src.climate_faq import get_faq_questions
from src.entity_extraction import extract_entities
from src.granite_client import generate_response


st.set_page_config(
    page_title="Climate Chatbot",
    page_icon=":speech_balloon:",
    layout="wide",
)


st.markdown(
    """
    <style>
    .main .block-container {
        max-width: 1000px;
        padding-top: 2rem;
    }
    .chat-header {
        padding: 1.5rem;
        border-radius: 0.75rem;
        background: #ecfdf5;
        border: 1px solid #a7f3d0;
        margin-bottom: 1rem;
    }
    .chat-header h1 {
        margin: 0 0 0.35rem 0;
        color: #065f46;
    }
    .chat-header p {
        margin: 0;
        color: #064e3b;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


st.markdown(
    """
    <div class="chat-header">
        <h1>Climate Chatbot</h1>
        <p>Ask about climate change, sustainability, SDG 13, and daily climate action.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": (
                "Hello! I am your local Climate Awareness Assistant. "
                "Ask me about climate change, carbon footprints, renewable energy, or SDG 13."
            ),
        }
    ]

if "last_entities" not in st.session_state:
    st.session_state.last_entities = []


with st.sidebar:
    st.subheader("Chat Controls")
    if st.button("Clear chat history", use_container_width=True):
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": "Chat cleared. What climate topic would you like to explore next?",
            }
        ]
        st.session_state.last_entities = []
        st.rerun()

    st.divider()
    st.caption("Local prototype features")
    st.markdown(
        """
        - Local RAG responses
        - Climate keyword matching
        - spaCy entity extraction
        - Session-based chat history
        """
    )

    st.divider()
    st.caption("Try an FAQ")
    for question in get_faq_questions()[:5]:
        st.markdown(f"- {question}")


for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


prompt = st.chat_input("Ask a climate question...")

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    st.session_state.last_entities = extract_entities(prompt)

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Searching local climate knowledge..."):
            response = generate_response(prompt)
            st.markdown(response)

    st.session_state.messages.append({"role": "assistant", "content": response})


st.divider()

st.subheader("Prototype Status")
col1, col2, col3 = st.columns(3)
col1.metric("Chat history", "Enabled")
col2.metric("Entity extraction", "Enabled")
col3.metric("Response engine", "Local RAG")

if st.session_state.last_entities:
    st.subheader("Extracted Entities")
    st.dataframe(st.session_state.last_entities, use_container_width=True, hide_index=True)
else:
    st.caption("Ask a question to see extracted climate topics, locations, activities, and quantities.")
