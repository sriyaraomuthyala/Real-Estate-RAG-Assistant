from uuid import uuid4
from dotenv import load_dotenv
from pathlib import Path

from langchain_community.document_loaders import WebBaseLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_classic.chains import RetrievalQAWithSourcesChain
from langchain_chroma import Chroma
from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings

load_dotenv()

CHUNK_SIZE = 1000
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

VECTOR_DIR = Path(__file__).parent / "resources/vectorstore"
COLLECTION_NAME = "Real-Estate"

llm = None
vector_store = None


def initialize_components():
    global llm, vector_store

    print("Initializing components")

    if llm is None:
        llm = ChatGroq(
            model="llama-3.3-70b-versatile",
            max_tokens=300
        )

    if vector_store is None:

        ef = HuggingFaceEmbeddings(
            model_name=EMBEDDING_MODEL
        )

        vector_store = Chroma(
            collection_name=COLLECTION_NAME,
            persist_directory=str(VECTOR_DIR),
            embedding_function=ef,
        )


def process_urls(urls):
    initialize_components()

    # Clear existing collection
    vector_store.reset_collection()

    print("Loading Data")

    loader = WebBaseLoader(urls)

    try:
        data = loader.load()
    except Exception as e:
        print(f"Error loading URLs: {e}")
        return

    # Check whether actual content was retrieved
    valid_documents = []

    for doc in data:
        content = doc.page_content.strip()

        if not content:
            print(f"Skipping empty document: {doc.metadata.get('source')}")
            continue

        if "access denied" in content.lower():
            print(
                f"Access denied for: "
                f"{doc.metadata.get('source')}"
            )
            continue

        valid_documents.append(doc)

    if not valid_documents:
        print("No valid documents were loaded.")
        return

    print(f"Successfully loaded {len(valid_documents)} document(s)")

    print("Splitting Text")

    text_splitter = RecursiveCharacterTextSplitter(
        separators=["\n\n", "\n", " "],
        chunk_size=CHUNK_SIZE,
        chunk_overlap=100
    )

    docs = text_splitter.split_documents(valid_documents)

    print(f"Created {len(docs)} chunks")

    print("Adding Documents to Vector DB")

    uuids = [str(uuid4()) for _ in docs]

    vector_store.add_documents(
        documents=docs,
        ids=uuids
    )

    print("Documents successfully added to Vector DB")
    return True, len(valid_documents)


def generate_response(query):
    if not vector_store:
        raise RuntimeError("Vector Database is not Initialted")
    chain = RetrievalQAWithSourcesChain.from_llm(llm=llm,retriever=vector_store.as_retriever())
    results = chain.invoke({"question":query}, return_only_outputs=True)
    sources = results.get("sources","")
    return results['answer'],sources


if __name__ == "__main__":

    urls = [
        "https://www.hindustantimes.com/business/mortgage-rates-today-30-year-loan-rises-to-6-861-as-inflation-and-war-keep-rates-high-101786461728974.html"
    ]

    process_urls(urls)
    
    answer,sources= generate_response("Tell me what was the 30 year fixed mortgage rate along with the date?")
    print(f"Answer:",answer)
    print(f"Sources:",sources)