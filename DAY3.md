# EvidenceIQ — Day 3: Source-grounded Q&A (without a paid API)

## What Day 3 adds

- A question-answering CLI on top of the **existing** Day 2 semantic index. Does not rebuild embeddings or download the NIST PDFs.
- Identifies explicit source-supported enumerations such as the NIST AI RMF's four functions, with exact PDF page and source URL.
- For general questions, returns the **verbatim most-relevant source sentence** instead of inventing a summary.
- Abstains when retrieved evidence is not sufficiently relevant.
- 12 offline unit tests for citation correctness, abstention, formatting and retrieval integration.
- Structured JSON output option for future FastAPI or Streamlit work.

**Accuracy/transparency note:** This Day 3 module is EXTRACTIVE Q&A, not a generative LLM. It never claims to be GPT, and its `similarity` metric is not an accuracy or confidence score. Its abstention heuristic cannot guarantee detection of all unsupported questions. A separate LLM integration and measurable answer-evaluation suite remain later project milestones.

## Install / merge into your existing project

Do **not** make another EvidenceIQ project. Do **not** delete `src`, `tests`, `data`, or `.venv`. Extract this ZIP, and **copy its `src` and `tests` folders into your existing** `C:\Users\saaks\Downloads\EvidenceIQ` folder. If Windows asks, choose *Merge folders*.

You should now have `src/answer.py` alongside `src/retrieval.py`, and `tests/test_answer.py` alongside Day 1/2 tests. `DAY3.md` goes in project root.

## Run in VS Code terminal

From your existing EvidenceIQ directory:

```powershell
.\.venv\Scripts\python.exe -m src.answer ask "What are the four functions of the NIST AI Risk Management Framework?"
.\.venv\Scripts\python.exe -m src.answer ask "Who won the 2025 FIFA World Cup?"
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The first question should be sourced to **NIST AI Risk Management Framework 1.0**, PDF page **25**, with the four functions **GOVERN, MAP, MEASURE, MANAGE** (your index uses physical PDF page numbering). The second should abstain. Total automated tests: **22** (4 Day 1 + 6 Day 2 + 12 Day 3).

### If something goes wrong

- `No module named src.answer`: the zip was copied into the wrong/nested folder; confirm `src/answer.py` appears next to `src/retrieval.py`.
- `No vector index yet`: the wrong project folder is open. Day 2 already saved `data/processed/embeddings.npy`; do not rebuild unless it's genuinely missing.
- Hugging Face warnings: caching and anonymous access warnings are typically informational; check the terminal's final error, if any.
- Answers may appear as copied quotes; that is **intentional** until an LLM-generation step is added.

## Example machine-readable output

```powershell
.\.venv\Scripts\python.exe -m src.answer ask "What are the four functions?" --json
```

## Day 4 preview

Evaluate retrieval and answer quality on a small reference set (Recall@K, citation accuracy, unsupported-answer rate). Then choose and test a resource-appropriate local or user-provided API LLM for abstractive generation, with citations validated against source passages.
