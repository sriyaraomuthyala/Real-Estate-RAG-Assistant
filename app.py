import streamlit as st

from rag import (
    initialize_components,
    process_urls,
    generate_response
)


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="Real Estate RAG Assistant",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# CUSTOM CSS
# ============================================================

st.markdown(
    """
    <style>

    /* ------------------------------------------------------
       GLOBAL
    ------------------------------------------------------ */

    .stApp {
        background-color: #f7f8fa;
    }

    .block-container {
        max-width: 1180px;
        padding-top: 2.5rem;
        padding-bottom: 4rem;
    }


    /* ------------------------------------------------------
       SIDEBAR
    ------------------------------------------------------ */

    section[data-testid="stSidebar"] {
        background-color: #ffffff;
        border-right: 1px solid #e5e7eb;
    }

    section[data-testid="stSidebar"] .block-container {
        padding: 2rem 1.3rem;
    }


    /* ------------------------------------------------------
       HEADER
    ------------------------------------------------------ */

    .logo {
        font-size: 1.6rem;
        font-weight: 750;
        color: #111827;
        letter-spacing: -0.5px;
    }

    .sidebar-description {
        color: #6b7280;
        font-size: 0.88rem;
        line-height: 1.5;
        margin-top: 0.3rem;
        margin-bottom: 1.7rem;
    }


    /* ------------------------------------------------------
       MAIN TITLE
    ------------------------------------------------------ */

    .main-title {
        font-size: 2.45rem;
        font-weight: 800;
        color: #111827;
        letter-spacing: -1.2px;
        margin-bottom: 0.2rem;
    }

    .main-subtitle {
        color: #6b7280;
        font-size: 1rem;
        margin-bottom: 1.8rem;
    }


    /* ------------------------------------------------------
       SECTION
    ------------------------------------------------------ */

    .section-title {
        color: #111827;
        font-size: 1rem;
        font-weight: 700;
        margin-bottom: 0.7rem;
    }


    /* ------------------------------------------------------
       STATUS
    ------------------------------------------------------ */

    .status {
        background-color: #ffffff;
        border: 1px solid #e5e7eb;
        border-radius: 10px;
        padding: 0.8rem 1rem;
        color: #4b5563;
        font-size: 0.9rem;
        margin-bottom: 1.5rem;
    }

    .status-ready {
        border-left: 4px solid #22c55e;
    }

    .status-empty {
        border-left: 4px solid #9ca3af;
    }


    /* ------------------------------------------------------
       URL SECTION
    ------------------------------------------------------ */

    .url-help {
        color: #6b7280;
        font-size: 0.82rem;
        margin-bottom: 0.7rem;
    }


    /* ------------------------------------------------------
       CHAT
    ------------------------------------------------------ */

    .welcome-box {
        background-color: #ffffff;
        border: 1px solid #e5e7eb;
        border-radius: 14px;
        padding: 1.5rem;
        margin-top: 1.5rem;
        margin-bottom: 1.5rem;
    }

    .welcome-title {
        font-size: 1.1rem;
        font-weight: 700;
        color: #111827;
        margin-bottom: 0.4rem;
    }

    .welcome-text {
        color: #6b7280;
        font-size: 0.9rem;
    }


    /* ------------------------------------------------------
       BUTTONS
    ------------------------------------------------------ */

    .stButton > button {
        border-radius: 8px;
        font-weight: 600;
        min-height: 2.5rem;
    }


    /* ------------------------------------------------------
       CHAT INPUT
    ------------------------------------------------------ */

    div[data-testid="stChatInput"] {
        border-radius: 12px;
    }


    /* ------------------------------------------------------
       SOURCES
    ------------------------------------------------------ */

    .source-item {
        background-color: #f9fafb;
        border: 1px solid #e5e7eb;
        border-radius: 8px;
        padding: 0.65rem 0.8rem;
        margin-bottom: 0.5rem;
        font-size: 0.82rem;
        word-break: break-word;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ============================================================
# SESSION STATE
# ============================================================

if "url_fields" not in st.session_state:

    st.session_state.url_fields = [""]


if "documents_loaded" not in st.session_state:

    st.session_state.documents_loaded = False


if "messages" not in st.session_state:

    st.session_state.messages = []


# ============================================================
# INITIALIZE RAG
# ============================================================

try:

    initialize_components()

except Exception as e:

    st.error(
        f"Could not initialize the RAG system: {e}"
    )

    st.stop()


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    # --------------------------------------------------------
    # Brand
    # --------------------------------------------------------

    st.markdown(
        '<div class="logo">🏠 Real Estate RAG</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <div class="sidebar-description">
        Build a searchable knowledge base from
        real-estate articles and ask questions about them.
        </div>
        """,
        unsafe_allow_html=True
    )

    # --------------------------------------------------------
    # Article Sources
    # --------------------------------------------------------

    st.markdown(
        '<div class="section-title">Article Sources</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="url-help">'
        'Add one or more article URLs.'
        '</div>',
        unsafe_allow_html=True
    )


    # --------------------------------------------------------
    # URL FIELDS
    # --------------------------------------------------------

    urls_to_process = []

    for i in range(
        len(st.session_state.url_fields)
    ):

        # URL field
        url = st.text_input(
            f"URL {i + 1}",
            value=st.session_state.url_fields[i],
            placeholder="https://example.com/article",
            key=f"url_input_{i}"
        )

        urls_to_process.append(
            url.strip()
        )


        # Remove button
        if len(
            st.session_state.url_fields
        ) > 1:

            if st.button(
                "Remove URL",
                key=f"remove_url_{i}"
            ):

                st.session_state.url_fields.pop(i)

                st.rerun()


    # --------------------------------------------------------
    # ADD URL BUTTON
    # --------------------------------------------------------

    if st.button(
        "+ Add another URL",
        use_container_width=True
    ):

        st.session_state.url_fields.append("")

        st.rerun()


    st.write("")


    # --------------------------------------------------------
    # BUILD KNOWLEDGE BASE
    # --------------------------------------------------------

    if st.button(
        "Build Knowledge Base",
        type="primary",
        use_container_width=True
    ):

        urls = [
            url
            for url in urls_to_process
            if url
        ]


        if not urls:

            st.warning(
                "Please add at least one article URL."
            )


        else:

            with st.spinner(
                "Loading and indexing articles..."
            ):

                try:

                    success, count = process_urls(
                        urls
                    )


                    if success:

                        st.session_state.documents_loaded = True

                        st.session_state.messages = []

                        st.success(
                            f"{count} article(s) indexed."
                        )

                    else:

                        st.session_state.documents_loaded = False

                        st.error(
                            "No valid articles could be loaded."
                        )

                except Exception as e:

                    st.error(
                        f"Could not process the articles: {e}"
                    )


    # --------------------------------------------------------
    # KNOWLEDGE BASE STATUS
    # --------------------------------------------------------

    st.divider()

    st.markdown(
        '<div class="section-title">Knowledge Base</div>',
        unsafe_allow_html=True
    )


    if st.session_state.documents_loaded:

        st.markdown(
            """
            <div class="status status-ready">
                <b>● Ready</b><br>
                Articles are indexed and ready to query.
            </div>
            """,
            unsafe_allow_html=True
        )


    else:

        st.markdown(
            """
            <div class="status status-empty">
                <b>○ Empty</b><br>
                Add articles to get started.
            </div>
            """,
            unsafe_allow_html=True
        )


    # --------------------------------------------------------
    # HOW IT WORKS
    # --------------------------------------------------------

    with st.expander("How it works"):

        st.markdown(
            """
            **1. Add article URLs**

            **2. Extract article content**

            **3. Split content into chunks**

            **4. Generate embeddings**

            **5. Store embeddings in Chroma**

            **6. Retrieve relevant context**

            **7. Generate an answer with Groq**
            """
        )


    st.caption(
        "LangChain · Chroma · Groq · HuggingFace"
    )


# ============================================================
# MAIN HEADER
# ============================================================

st.markdown(
    '<div class="main-title">'
    'Real Estate RAG Assistant'
    '</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="main-subtitle">'
    'Ask questions about the real-estate articles '
    'in your knowledge base.'
    '</div>',
    unsafe_allow_html=True
)


# ============================================================
# MAIN STATUS
# ============================================================

if st.session_state.documents_loaded:

    st.markdown(
        """
        <div class="status status-ready">
            <b>Knowledge base ready</b>
            &nbsp; · &nbsp;
            Ask a question below.
        </div>
        """,
        unsafe_allow_html=True
    )


else:

    st.markdown(
        """
        <div class="status status-empty">
            Add article URLs from the sidebar to begin.
        </div>
        """,
        unsafe_allow_html=True
    )


# ============================================================
# EXAMPLE QUESTIONS
# ============================================================

st.markdown(
    '<div class="section-title">Example questions</div>',
    unsafe_allow_html=True
)


examples = [

    "What was the 30-year fixed mortgage rate?",

    "What date was the rate reported?",

    "Why are mortgage rates changing?"

]


columns = st.columns(3)


for i, question in enumerate(examples):

    with columns[i]:

        if st.button(
            question,
            key=f"example_question_{i}",
            use_container_width=True
        ):

            st.session_state.selected_question = question


# ============================================================
# CHAT HISTORY
# ============================================================

for message in st.session_state.messages:

    with st.chat_message(
        message["role"]
    ):

        st.markdown(
            message["content"]
        )


        sources = message.get(
            "sources",
            []
        )


        if sources:

            with st.expander(
                "Sources"
            ):

                for source in sources:

                    st.markdown(
                        f'<div class="source-item">'
                        f'{source}'
                        f'</div>',
                        unsafe_allow_html=True
                    )


# ============================================================
# CHAT INPUT
# ============================================================

selected_question = st.session_state.pop(
    "selected_question",
    None
)


query = st.chat_input(
    "Ask about your real-estate articles..."
)


if selected_question:

    query = selected_question


# ============================================================
# PROCESS QUESTION
# ============================================================

if query:

    # --------------------------------------------------------
    # Check Knowledge Base
    # --------------------------------------------------------

    if not st.session_state.documents_loaded:

        st.warning(
            "Please add and process at least one article first."
        )


    else:

        # ----------------------------------------------------
        # Store User Message
        # ----------------------------------------------------

        st.session_state.messages.append(
            {
                "role": "user",
                "content": query
            }
        )


        # ----------------------------------------------------
        # Display User Message
        # ----------------------------------------------------

        with st.chat_message("user"):

            st.markdown(query)


        # ----------------------------------------------------
        # Generate AI Response
        # ----------------------------------------------------

        with st.chat_message("assistant"):

            with st.spinner(
                "Searching your knowledge base..."
            ):

                try:

                    answer, sources = generate_response(
                        query
                    )


                    # ----------------------------------------
                    # Display answer
                    # ----------------------------------------

                    st.markdown(answer)


                    # ----------------------------------------
                    # Process sources
                    # ----------------------------------------

                    source_list = [

                        source.strip()

                        for source in sources.split("\n")

                        if source.strip()

                    ]


                    # ----------------------------------------
                    # Display sources
                    # ----------------------------------------

                    if source_list:

                        with st.expander(
                            "Sources"
                        ):

                            for source in source_list:

                                st.markdown(
                                    f'<div class="source-item">'
                                    f'{source}'
                                    f'</div>',
                                    unsafe_allow_html=True
                                )


                    # ----------------------------------------
                    # Store assistant response
                    # ----------------------------------------

                    st.session_state.messages.append(
                        {
                            "role": "assistant",
                            "content": answer,
                            "sources": source_list
                        }
                    )


                except Exception as e:

                    error_message = (
                        "I couldn't generate a response. "
                        f"Error: {e}"
                    )


                    st.error(
                        error_message
                    )


                    st.session_state.messages.append(
                        {
                            "role": "assistant",
                            "content": error_message,
                            "sources": []
                        }
                    )