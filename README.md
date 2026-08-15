# 🏠 Real Estate RAG Assistant

An AI-powered research assistant that transforms real-estate articles into a searchable knowledge base and lets users ask natural-language questions about them.

Instead of manually searching through multiple articles for a specific rate, date, statistic, or market trend, the application uses **Retrieval-Augmented Generation (RAG)** to retrieve the most relevant information from the provided sources and generate an answer grounded in that content.

# LIVE DEMO
---
[DEMO - Real Estate RAG Assistant.webm](https://github.com/user-attachments/assets/20ad1e2c-def2-403e-9b5f-c78521b3f997)

If active the app can be tested here  - https://real-estate-rag-assistant.streamlit.app/

## ✨ What It Does

The application allows users to:

- Add multiple real-estate article URLs
- Dynamically add or remove URL fields
- Extract and process article content
- Build a searchable knowledge base
- Ask natural-language questions about the indexed articles
- Retrieve relevant information using semantic search
- Generate answers using Llama 3.3 70B through Groq
- View the sources used to generate each response
- Ask follow-up questions within the same knowledge base

### The workflow

**Add URLs → Extract Content → Split Documents → Generate Embeddings → Store in Chroma → Retrieve Relevant Context → Generate Answer**

---

## 🧠 How the RAG Pipeline Works

```text
                    ┌─────────────────────┐
                    │     Article URLs    │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │    WebBaseLoader    │
                    │   Extract Web Data  │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │  Text Splitter      │
                    │                     │
                    │  Chunk Size: 1000   │
                    │  Overlap: 100       │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │ HuggingFace         │
                    │ Embeddings          │
                    │                     │
                    │ all-MiniLM-L6-v2    │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │      Chroma         │
                    │   Vector Database   │
                    └──────────┬──────────┘
                               │
                         User Question
                               │
                               ▼
                    ┌─────────────────────┐
                    │  Similarity Search  │
                    │                     │
                    │ Retrieve relevant   │
                    │ document chunks     │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │    Groq + Llama     │
                    │       3.3 70B       │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │   Answer + Sources  │
                    └─────────────────────┘

**1. URL Ingestion**

Users can provide one or multiple real-estate article URLs through the Streamlit interface.

The application uses WebBaseLoader to retrieve the content from those pages.

**2. Document Processing**

The extracted content is divided into smaller chunks using RecursiveCharacterTextSplitter.

The current configuration uses:

Chunk size: 1000 characters
Chunk overlap: 100 characters

This allows the retrieval system to work with focused pieces of information while maintaining contextual continuity between chunks.

**3. Embeddings**

Each document chunk is converted into a numerical vector using:

sentence-transformers/all-MiniLM-L6-v2

These embeddings capture the semantic meaning of the text, allowing the system to retrieve information based on meaning rather than exact keyword matches.

**4. Vector Storage**

The generated embeddings are stored locally using ChromaDB.

This creates a searchable semantic index of the uploaded articles.

**5. Retrieval**

When a user asks a question, the application performs a similarity search against the vector database.

The most relevant document chunks are retrieved and passed to the language model as context.

**6. Generation**

The retrieved context is provided to:
Llama 3.3 70B
       ↓
     Groq
The model uses the retrieved information to generate the final answer.

The application also returns the sources associated with the retrieved information, making the response easier to verify.

**🎯 Example**

Suppose a user adds an article discussing mortgage rates.

They can ask:

    What was the 30-year fixed mortgage rate and when was it reported?

Instead of sending the entire article to the LLM, the system:
Question
   ↓
Semantic Search
   ↓
Relevant article chunks
   ↓
Llama 3.3 70B
   ↓
Answer + Sources
