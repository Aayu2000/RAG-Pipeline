# Local RAG Pipeline (FAISS + Ollama)

A modular Retrieval-Augmented Generation (RAG) project adapted from the [`krishnaik06/RAG-Tutorials`](https://github.com/krishnaik06/RAG-Tutorials) architecture, updated to run offline (after initial model downloads) using a local **Ollama** LLM (`llama3.2:latest`), **SentenceTransformers** (`all-MiniLM-L6-v2`) embeddings, and a persisted **FAISS** vector store.

## Features

- **Modular ingestion pipeline:** Loads local documents from the `data/` directory for indexing.
- **Chunking & embeddings:** Splits text into chunks and generates dense vector embeddings locally with `all-MiniLM-L6-v2` (no external embedding API required).
- **Persistent FAISS vector store:** Builds, saves, and reloads the local vector index and metadata inside `faiss_store/` automatically on first run.
- **Local LLM summarization:** Uses `ChatOllama` (`langchain-ollama`) connected to `llama3.2:latest` on `http://127.0.0.1:11434` with `temperature=0`, `num_ctx=4096`, and `num_predict=512` for repeatable, lightweight CPU inference.

## Project Structure

```text
.
├── data/                   # Source documents to ingest and index
├── faiss_store/            # Auto-generated FAISS index & metadata (gitignored)
├── src/
│   ├── data_loader.py      # Document loading utilities
│   ├── embedding.py        # Text chunking and embedding generation
│   ├── vectorstore.py      # FAISS index creation, persistence, and querying
│   └── search.py           # RAGSearch class using local Ollama for summarization
├── app.py                  # Example entry point
├── .env                    # Optional local environment variables (gitignored)
├── .gitignore
├── requirements.txt
└── README.md
```

## How It Works

1. **Document Ingestion (`src/data_loader.py`):** Reads supported source files from the `data/` folder.
2. **Chunking & Embeddings (`src/embedding.py`):** Splits documents into smaller segments and converts them into vector embeddings using `all-MiniLM-L6-v2`.
3. **Vector Indexing (`src/vectorstore.py`):** Stores embeddings and metadata inside `faiss_store/` (`faiss.index` and `metadata.pkl`). Subsequent runs load the persisted index directly instead of rebuilding it.
4. **Retrieval & Generation (`src/search.py`):** Embeds the user query, retrieves the top-`k` matching chunks from FAISS, builds a grounded prompt, and invokes local Ollama (`llama3.2:latest`) to summarize the answer.

## Prerequisites

- **Python 3.11+**
- **Git**
- **Ollama** installed and running locally

Pull the default model once:

```bash
ollama pull llama3.2:latest
```

*(Optionally, you can pass `llm_model="gemma3:4b"` or another locally pulled text model to `RAGSearch(...)` if you have more RAM/CPU headroom.)*

## Setup & Installation

### 1. Clone the repository

```bash
git clone https://github.com/Aayu2000/RAG-Pipeline.git
cd RAG-Pipeline
```

### 2. Create and activate a virtual environment

**Windows (PowerShell):**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure optional environment variables

Create a `.env` file in the project root if you want to override the default Ollama endpoint:

```env
OLLAMA_BASE_URL=http://127.0.0.1:11434
```

*(Note: `.env` is ignored by `.gitignore` and should not be committed.)*

## Running the Project

1. Make sure Ollama is running—either via the desktop tray app **or** by starting the server in a separate terminal (skip the command if the tray app is already running to avoid a port `11434` conflict):

   ```bash
   ollama serve
   ```

2. Place the documents you want to query inside the `data/` folder.

3. Run the search pipeline from the project root:

   ```bash
   python -m src.search
   ```

   On the first run, `faiss_store/` is built automatically from `data/` (ensure `src/search.py` imports `load_all_documents` as `from src.data_loader import load_all_documents` when running from the project root). On later runs, the existing index is loaded from disk. If you change your source documents in `data/`, delete `faiss_store/` and re-run to rebuild the index.

4. Or launch the entry-point script:

   ```bash
   python app.py
   ```

## Vectorless RAG Pipeline (PageIndex + Gemini)

In addition to the local FAISS + Ollama pipeline, this repository includes a **Vectorless RAG** workflow powered by **PageIndex** and **Gemini** (via the OpenAI-compatible endpoint).

### Sample Document & Evaluation Test Suite

- **Sample PDF (repository root):** The 34-page **NovaStack AI Academy — Advanced Route of Learning AI (2025–2026 Cohort)** syllabus PDF used to test the vectorless RAG pipeline is located directly in the **root of this repository**.
- **Evaluation Excel sheet (`Questions_To_Test_Current_Vectorless_RAG.xlsx`):** An Excel workbook is included in the repository to systematically test and log results for the vectorless RAG pipeline across 18 questions:
  - **Single-Node Lookup** (Easy — tests tree navigation)
  - **Exact Numeric / Table Facts** (Medium — tests structured reading)
  - **Multi-Section / Cross-Reference Reasoning** (Hard — tests multi-hop reasoning across modules)
  - **Out-of-Scope / Unanswerable Traps** (tests abstention and guardrails)

### What Changed (PageIndex-Only Fix)

- **Tree schema alignment (`_get_page_bounds` + `compress`):** Current PageIndex tree nodes store `start_index`, `end_index`, and `summary` instead of `page_index` and `text`, so the original `compress()` was sending blank summaries and `"?"` pages to Gemini.
- **Fetching actual page text (`generate_answer`):** `get_tree()` returns structure and summaries without full text, so `generate_answer()` now calls `pi_client.get_page_content(doc_id, page_range)` directly (reading each item's `page` and `text` keys) with `seen_pages` deduplication to avoid sending overlapping pages twice.
- **Safe ID matching (`find_nodes_by_ids`):** Converts `target_ids` to a string set for reliable matching regardless of `int`/`str` formatting.
- **Updated signature (`vectorless_rag`):** Accepts `doc_id` (to pass into `get_page_content`) and an optional `model` parameter so PyMuPDF is not needed anywhere in the pipeline.

## Acknowledgments & License

- Core modular architecture (`src/` and FAISS workflow) is adapted from [`krishnaik06/RAG-Tutorials`](https://github.com/krishnaik06/RAG-Tutorials), which is licensed under **GPL-3.0**.
- Distributed under the terms of the **GPL-3.0** license (see `LICENSE` for details).