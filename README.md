# Chat with PDF

A local-first Retrieval-Augmented Generation (RAG) app. Upload a PDF, ask questions, and receive answers grounded in retrieved document passages with page references.

## Features

- Streamlit web interface
- PDF text extraction with `pypdf`
- Semantic retrieval with Sentence Transformers + FAISS
- Local answer generation through Ollama
- No hosted API key required
- Displays the passages used to answer each question

## Requirements

- Windows 10/11, macOS, or Linux
- Python 3.10–3.12 recommended
- Ollama installed and running
- 8 GB RAM minimum; 16 GB+ recommended
- Internet required once to install packages and download models

## 1. Install Ollama and download a model

Install Ollama from https://ollama.com/download, then open a terminal:

```bash
ollama pull qwen2.5:7b
ollama list
```

The app defaults to `qwen2.5:7b`; `ollama list` shows models already downloaded.

## 2. Set up the Python project

```bash
git clone https://github.com/YOUR-USERNAME/chat-with-pdf.git
cd chat-with-pdf

python -m venv .venv
```

Activate the environment:

**Windows PowerShell**
```powershell
.venv\Scripts\Activate.ps1
```

**macOS/Linux**
```bash
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## 3. Run the app

Make sure Ollama is running, then:

```bash
streamlit run app.py
```

Open the local URL shown in the terminal (usually http://localhost:8501).

## Configuration

Defaults:
- Ollama URL: `http://localhost:11434`
- Chat model: `qwen2.5:7b`
- Embedding model: `sentence-transformers/all-MiniLM-L6-v2`

Override with environment variables:

**PowerShell**
```powershell
$env:OLLAMA_CHAT_MODEL="qwen2.5:7b"
$env:OLLAMA_URL="http://localhost:11434"
streamlit run app.py
```

## How it works

1. Extract text from each PDF page.
2. Split text into overlapping chunks.
3. Convert chunks into semantic vectors.
4. Store vectors in an in-memory FAISS index.
5. Retrieve the most relevant chunks for a question.
6. Send only those passages to Ollama to generate an answer.

## Limitations

- Scanned/image-only PDFs need OCR; this starter version reports when no selectable text is found.
- The index is held in memory and is rebuilt when a new PDF is uploaded.
- Answers can still be incorrect. Verify important details against the original PDF.
- This starter app processes one PDF at a time.

## Troubleshooting

**Ollama connection error**
- Open the Ollama desktop app, or run `ollama serve`.
- Check `http://localhost:11434` is reachable.

**Model not found**
```bash
ollama pull qwen2.5:7b
ollama list
```

**Installation errors on Windows**
- Use Python 3.10–3.12 in a fresh virtual environment.
- Upgrade pip before installing requirements.

## Suggested GitHub topics

`python` `streamlit` `chat-with-pdf` `rag` `ollama` `faiss` `sentence-transformers` `generative-ai`

## License

MIT. See [LICENSE](LICENSE).
