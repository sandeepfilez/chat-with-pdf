import os
import requests
import streamlit as st
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer
import numpy as np
import faiss

APP_TITLE = "Chat with PDF"
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
CHAT_MODEL = os.getenv("OLLAMA_CHAT_MODEL", "qwen2.5:7b")
EMBED_MODEL = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")

st.set_page_config(page_title=APP_TITLE, page_icon="📄", layout="wide")
st.title("📄 Chat with PDF")
st.caption("Ask questions about your PDF documents. Your documents are processed locally.")

@st.cache_resource
def load_embedder():
    return SentenceTransformer(EMBED_MODEL)

def extract_pdf(uploaded_file):
    reader = PdfReader(uploaded_file)
    pages = []
    for page_num, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        if text.strip():
            pages.append((page_num, text))
    return pages

def chunk_pages(pages, chunk_size=900, overlap=150):
    chunks = []
    for page_num, text in pages:
        text = " ".join(text.split())
        start = 0
        while start < len(text):
            piece = text[start:start + chunk_size].strip()
            if piece:
                chunks.append({"page": page_num, "text": piece})
            start += max(1, chunk_size - overlap)
    return chunks

def build_index(chunks):
    model = load_embedder()
    vectors = model.encode([c["text"] for c in chunks], normalize_embeddings=True)
    vectors = np.asarray(vectors, dtype="float32")
    index = faiss.IndexFlatIP(vectors.shape[1])
    index.add(vectors)
    return index

def retrieve(question, chunks, index, k=4):
    q = load_embedder().encode([question], normalize_embeddings=True)
    q = np.asarray(q, dtype="float32")
    scores, ids = index.search(q, min(k, len(chunks)))
    return [chunks[i] for i in ids[0] if i >= 0]

def ask_ollama(question, context):
    prompt = f"""Answer the question using only the context below.
If the answer is not present, say: "I couldn't find that information in the uploaded PDF."
Cite page numbers when possible. Do not invent facts.

CONTEXT:
{context}

QUESTION:
{question}
"""
    response = requests.post(
        f"{OLLAMA_URL}/api/chat",
        json={
            "model": CHAT_MODEL,
            "messages": [{"role": "user", "content": prompt}],
            "stream": False,
            "options": {"temperature": 0.2}
        },
        timeout=180
    )
    response.raise_for_status()
    return response.json()["message"]["content"]

with st.sidebar:
    st.header("Settings")
    st.write(f"**Ollama model:** `{CHAT_MODEL}`")
    st.write(f"**Ollama server:** `{OLLAMA_URL}`")
    st.info("Start Ollama and download the model before asking questions.")

uploaded = st.file_uploader("Upload a PDF", type=["pdf"])
if uploaded:
    if st.session_state.get("file_name") != uploaded.name:
        with st.spinner("Reading PDF and building search index..."):
            pages = extract_pdf(uploaded)
            chunks = chunk_pages(pages)
            if not chunks:
                st.error("No selectable text found. This version does not include OCR for scanned PDFs.")
                st.stop()
            st.session_state["chunks"] = chunks
            st.session_state["index"] = build_index(chunks)
            st.session_state["file_name"] = uploaded.name
            st.session_state["messages"] = []
        st.success(f"Indexed {len(pages)} text pages into {len(chunks)} searchable sections.")

    for msg in st.session_state.get("messages", []):
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    question = st.chat_input("Ask a question about this PDF...")
    if question:
        st.session_state["messages"].append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.markdown(question)
        with st.chat_message("assistant"):
            try:
                with st.spinner("Searching the PDF and generating an answer..."):
                    matches = retrieve(question, st.session_state["chunks"], st.session_state["index"])
                    context = "\n\n".join(
                        f"[Page {m['page']}] {m['text']}" for m in matches
                    )
                    answer = ask_ollama(question, context)
                st.markdown(answer)
                with st.expander("View retrieved PDF passages"):
                    for m in matches:
                        st.markdown(f"**Page {m['page']}**")
                        st.write(m["text"])
                st.session_state["messages"].append({"role": "assistant", "content": answer})
            except requests.exceptions.ConnectionError:
                st.error("Cannot connect to Ollama. Open Ollama and confirm it is running.")
            except requests.exceptions.HTTPError as e:
                st.error(f"Ollama returned an error: {e}. Check that the model is downloaded.")
            except Exception as e:
                st.error(f"Something went wrong: {e}")
else:
    st.info("Upload a text-based PDF to begin.")
    st.markdown("""
    **Features**
    - Local PDF text extraction
    - Semantic search over document chunks
    - Answers generated by a local Ollama model
    - Page-aware retrieved context
    - No cloud API key required
    """)
