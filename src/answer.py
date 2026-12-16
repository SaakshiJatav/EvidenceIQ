"""EvidenceIQ Day 3: source-grounded, *extractive* document Q&A.

This stage REUSES Day 2's saved vector index. It does not use a generative
language model; answers are constrained to text retrieved from the source PDFs.

Run:
    python -m src.answer ask "What are the four functions of the NIST AI RMF?"
    python -m src.answer ask "Who won the 2025 FIFA World Cup?"

All claims are backed by document/page references. Similarity is NOT confidence.
"""
from __future__ import annotations

import argparse
import json
import re
from typing import Callable

from src.retrieval import search

ABSTENTION = (
    "I couldn't find sufficiently relevant evidence in the indexed NIST "
    "documents to answer that question."
)

# Common question words are intentionally excluded from evidence-overlap scoring.
STOPWORDS = frozenset("""
a an and are as at be by can could did do does for from has have how i in into
is it its me my of on or our should that the their them there these this those
to was were what when where which who why will with would you your about tell
please give explain describe list name identify using based according also
""".split())


def tokens(value: str) -> set[str]:
    """Small dependency-free tokenizer for *evidence selection*, not embeddings."""
    words = re.findall(r"[a-z0-9]+", value.lower())
    result = set()
    for word in words:
        if word in STOPWORDS or len(word) < 2:
            continue
        # Limited plural normalisation helps "functions" match "function".
        if len(word) > 5 and word.endswith("s") and not word.endswith("ss"):
            word = word[:-1]
        result.add(word)
    return result


def sentences(text: str) -> list[str]:
    """Split PDF text conservatively, maintaining actual source text verbatim."""
    clean = re.sub(r"\s+", " ", text).strip()
    if not clean:
        return []
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9])", clean)
    return [part.strip() for part in parts if len(part.strip()) >= 30]


def overlap(question: str, passage: str) -> tuple[float, int]:
    q = tokens(question)
    if not q:
        return 0.0, 0
    common = q & tokens(passage)
    return len(common) / len(q), len(common)


def extract_enumerated_functions(question: str, passage: str) -> str | None:
    """Answer 'four functions' only when source text explicitly enumerates them.

    This is generic pattern recognition, not a hardcoded NIST answer.
    """
    if not re.search(r"\b(?:four|4)\s+(?:core\s+)?functions?\b", question, re.I):
        return None
    # Require explicit wording and a colon in the source passage.
    for match in re.finditer(r"\b(?:four|4)\s+(?:core\s+)?functions?\s*:\s*", passage, re.I):
        tail = passage[match.end():match.end()+130].split(".", 1)[0]
        labels = re.findall(r"\b[A-Z]{3,}\b", tail)
        if len(labels) == 4:
            return f"The four functions are {', '.join(labels[:-1])}, and {labels[-1]}."
    return None


def cite(chunk: dict, similarity: float) -> dict:
    page = int(chunk["page"])
    url = str(chunk["source_url"])
    return {
        "document": chunk["title"],
        "page": page,
        "url": url.split("#", 1)[0] + f"#page={page}",
        "chunk_id": chunk["chunk_id"],
        "similarity": round(float(similarity), 3),
    }


def _valid_match(match: dict) -> bool:
    if not isinstance(match, dict) or not isinstance(match.get("chunk"), dict):
        return False
    row = match["chunk"]
    return bool(all(row.get(k) for k in ("title", "text", "page", "source_url", "chunk_id"))
                and isinstance(match.get("similarity"), (float, int)))


def compose_answer(question: str, matches: list[dict]) -> dict:
    """Select directly attributable evidence; abstain when evidence is weak.

    This is conservative by design. For non-list queries, an exact sentence from
    the cited PDF is returned rather than a hallucinated abstractive summary.
    """
    if not question or not question.strip():
        raise ValueError("Question cannot be blank")
    valid = [m for m in matches if _valid_match(m)]
    if not valid:
        return {"status": "insufficient_evidence", "answer": ABSTENTION, "citations": []}

    # A directly enumerated answer is preferred over semantically similar but
    # unresponsive passages (e.g., PDF cover pages, metadata).
    special = []
    for m in valid:
        fact = extract_enumerated_functions(question, m["chunk"]["text"])
        if fact:
            special.append((m, fact))
    if special:
        winner, fact = max(special, key=lambda item: item[0]["similarity"])
        return {
            "status": "answered",
            "answer": fact + " [1]",
            "citations": [cite(winner["chunk"], winner["similarity"])],
            "method": "source-enumeration",
        }

    ranked = []
    q_terms = tokens(question)
    for match in valid:
        row = match["chunk"]
        for sentence in sentences(row["text"]):
            coverage, n_common = overlap(question, sentence)
            # Reject one-word coincidence or generic topical matches.
            required_common = 1 if len(q_terms) <= 2 else 2
            if coverage < 0.40 or n_common < required_common or match["similarity"] < 0.48:
                continue
            # Prefer sentences that address more query terms, then similarity.
            combined = coverage + 0.20 * float(match["similarity"])
            ranked.append((combined, match, sentence))

    if not ranked:
        return {"status": "insufficient_evidence", "answer": ABSTENTION, "citations": []}

    ranked.sort(key=lambda item: item[0], reverse=True)
    _, winner, sentence = ranked[0]
    # Keep the exact source sentence: no unsupported synthesis.
    return {
        "status": "evidence_found",
        "answer": "Relevant source passage: “" + sentence + "” [1]",
        "citations": [cite(winner["chunk"], winner["similarity"])],
        "method": "extractive",
    }


def ask(question: str, *, top_k: int = 12,
        retrieve: Callable[..., list[dict]] | None = None) -> dict:
    if top_k < 1:
        raise ValueError("top_k must be >= 1")
    if not question or not question.strip():
        raise ValueError("Question cannot be blank")
    retriever = retrieve if retrieve is not None else search
    result = compose_answer(question, retriever(question, k=top_k))
    return {"question": question, **result}


def main() -> None:
    parser = argparse.ArgumentParser(description="EvidenceIQ: cited, extractive PDF question-answering")
    sub = parser.add_subparsers(dest="command", required=True)
    cmd = sub.add_parser("ask", help="Answer from indexed NIST PDF evidence")
    cmd.add_argument("question", help="Question in quotation marks")
    cmd.add_argument("--top-k", type=int, default=12, help="Retrieve top N source chunks (default 12)")
    cmd.add_argument("--json", action="store_true", help="Machine-readable output for later API work")
    args = parser.parse_args()
    try:
        result = ask(args.question, top_k=args.top_k)
    except (FileNotFoundError, ValueError, RuntimeError) as exc:
        parser.exit(2, f"EvidenceIQ Day 3 error: {exc}\n")
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print("\nEVIDENCEIQ DAY 3 — SOURCE-GROUNDED Q&A")
        print("Question: " + result["question"])
        print("Answer: " + result["answer"])
        for i, ref in enumerate(result["citations"], start=1):
            print(f"[{i}] {ref['document']} — PDF page {ref['page']}")
            print(f"    {ref['url']}")
        if result["citations"]:
            print("Note: retrieved similarity is not model confidence. Content comes from cited PDFs.")
        print("DAY 3 Q&A COMPLETE — " + result["status"].upper())


if __name__ == "__main__":
    main()
