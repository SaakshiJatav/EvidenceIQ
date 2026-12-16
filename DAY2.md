# EvidenceIQ — Day 2: Real Semantic Retrieval

## What this adds

- Real dense text embeddings with `BAAI/bge-small-en-v1.5` through FastEmbed / ONNX Runtime (CPU, no API key).
- Cosine similarity over the **existing** Day 1 NIST page-linked chunks.
- Source document, PDF page number, URL, and chunk ID for every retrieved passage.
- Saved local `embeddings.npy` index; checks its fingerprint against the source chunks to avoid stale retrieval.
- Six offline automated tests. No fake evaluation metrics and no invented AI answers.

## Windows instructions (VS Code)

**Important:** Merge these files into the **same `EvidenceIQ` folder** you used for Day 1. Make sure `src/retrieval.py` sits alongside `src/ingest.py`, not in a nested `EvidenceIQ/EvidenceIQ/` folder.

Open the existing EvidenceIQ folder in VS Code, then run these commands **once each**, one after another in Terminal -> New Terminal:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-day2.txt
.\.venv\Scripts\python.exe -m src.retrieval build
.\.venv\Scripts\python.exe -m src.retrieval search "What are the four functions of the NIST AI Risk Management Framework?"
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

### What to expect

1. The first installation downloads a CPU inference library, and the **first** `build` downloads the free public embedding model once. A working internet connection and free disk space are needed. No paid API or GPU.
2. `build`: `DAY 2 INDEX READY: 223 chunks x 384 dimensions.` (223 if Day 1 had 223 chunks).
3. `search`: 3 relevant NIST passages, each showing document title, PDF page, a PDF source link, similarity and extracted snippet. **Similarity is not a prediction confidence.**
4. Tests: `Ran 10 tests` and `OK` (4 Day 1 tests plus 6 Day 2 tests).

Day 2 retrieves evidence only. The AI answer-generation component is intentionally scheduled for a later day. A model-generated answer is not claimed here.

## Common one-time issues

- **Missing `chunks.jsonl`**: You opened a different folder; open the Day 1 `EvidenceIQ` folder with `data/processed/chunks.jsonl`. Do not rerun ingestion unless the file is genuinely missing.
- **First build cannot download model**: Check Wi-Fi and rerun **only** the build command; the downloaded model cache will be reused.
- **Wrong index / source changed**: Run **only** `... -m src.retrieval build` to regenerate vectors from new chunks.
- **Windows long-path extraction**: Extract the ZIP into the existing `EvidenceIQ` folder instead of creating another nested folder.

## Day 3 preview

Add retrieval evaluation questions with expected source pages, measure Recall@K and inspect failed retrievals before integrating any language model.
