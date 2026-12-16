# EvidenceIQ — Day 4: Local LLM generation over cited NIST evidence

## What is new

- `src/generate.py` — a real local LLM integration using Ollama's official local HTTP API (`/api/chat`).
- Reuses Day 2's saved **223-chunk vector index** and Day 3's **source-evidence gate**. Does not redownload NIST PDFs, regenerate embeddings, retrain models or replace earlier files.
- For an answerable question: select a source passage, ask the local LLM to write a concise answer using **only cited PDF evidence**, apply basic checks, and attach the PDF citation in application code (not invented by the LLM).
- For unsupported questions: abstain **before** calling the LLM.
- For invalid/unsupported-looking model output: explicitly fall back to Day 3's source-based extractive answer.
- `tests/test_generate.py` adds **11 offline unit tests** that do not need Ollama or the Internet.

**Integrity note:** A source check and lexical guard do NOT guarantee factual correctness. A small 0.6B model can make errors. Later project milestones must add systematic evaluation, stronger reranking and human review. Day 4 produces *real LLM-based generation*, not just extractive answers, when `Status: generated` is displayed.

## Exact merge steps (Windows)

1. Download and extract `EvidenceIQ_Day4_Addon.zip`.
2. Open the **extracted** folder and copy `src`, `tests`, and `DAY4.md`.
3. Paste into your existing `C:\Users\saaks\Downloads\EvidenceIQ` directory, allowing Windows to *merge* `src` and `tests`.
4. Make sure `src/generate.py` is next to `src/answer.py` and `src/retrieval.py`.
5. Do not delete `.venv`, `data/processed`, or any Day 1–3 files. Do not copy the entire `EvidenceIQ` directory into itself.

## Local model runtime (one-time setup — necessary for real LLM generation)

Ollama is an **additional app** needed to run a real generative model locally. It is not a Python dependency and it is not bundled with this project. Download from official source: <https://ollama.com/download/windows>. It requires Windows 10 22H2+ and several GB free disk space for the application plus model. If you cannot install it yet, **run the tests only**, and postpone the real LLM check without touching Day 1–3.

After installation, start Ollama. Open a **new terminal** (so `ollama` is in PATH) and run once:

```powershell
ollama pull qwen3:0.6b
```

This small **523 MB model** runs locally on a CPU (potentially slow). We chose this size to reduce laptop workload. Do **not** run `ollama pull qwen3` without `:0.6b` — that defaults to a much bigger model.

## Run in VS Code terminal (from existing EvidenceIQ directory)

```powershell
.\.venv\Scripts\python.exe -m src.generate check
.\.venv\Scripts\python.exe -m src.generate ask "What are the four functions of the NIST AI Risk Management Framework?"
.\.venv\Scripts\python.exe -m src.generate ask "Who won the 2025 FIFA World Cup?"
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

### Expected behavior

- `LOCAL LLM READY: qwen3:0.6b`
- The NIST answer has **GOVERN, MAP, MEASURE, MANAGE**, a link to **PDF page 25**, and one of two clearly identified statuses:
  - `generated`: local LLM response passed basic evidence checks (Day 4 generative path working).
  - `extractive_fallback`: local LLM response was rejected; the original source-grounded extractive answer is safely shown instead. **Do not** claim generative success based on fallback.
- Unsupported FIFA question returns `insufficient_evidence`, with `LLM used: False`.
- Unit tests: **33 tests** (`4 + 6 + 12 + 11`), ending in `OK`.

### Troubleshooting (only if needed)

- `ollama is not recognized`: Open a **new** VS Code terminal after the official app installation, or restart VS Code once.
- `Cannot reach local Ollama`: Open the Ollama app; its local service should listen on `127.0.0.1:11434`.
- `Model not available`: Run `ollama pull qwen3:0.6b` (one time).
- `No vector index yet`: Confirm you are in the **same** Day 1–3 directory with `data/processed/embeddings.npy`; do not rebuild until checking the actual directory.
- Slow generation: 0.6B model runs on CPU with variable speed; close heavy applications, avoid concurrent builds.

## Scope discipline

Do not publish an unsupported claim of 'zero hallucinations', 'enterprise production-ready' or 'fully evaluated RAG'. A model-generated answer with a citation is not automatically correct. Document-grounded generation is the goal; Day 5 should build a focused evaluation suite for evidence recall, answer accuracy and abstention.
