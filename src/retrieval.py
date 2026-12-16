"""EvidenceIQ Day 2: on-device semantic embeddings and cited passage retrieval.

Consumes Day 1's data/processed/chunks.jsonl. No PDF re-ingestion needed.

Examples:
    python -m src.retrieval build
    python -m src.retrieval search "What are the four AI RMF functions?"

This stage retrieves passages, not generated answers. Similarity is not confidence.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

from src.ingest import PROCESSED

MODEL_NAME = "BAAI/bge-small-en-v1.5"
CHUNKS_FILE = PROCESSED / "chunks.jsonl"
INDEX_FILE = PROCESSED / "embeddings.npy"
INDEX_META_FILE = PROCESSED / "embeddings_meta.json"
MODEL_CACHE = PROCESSED / "model_cache"


def load_chunks(path: Path = CHUNKS_FILE) -> list[dict]:
    if not path.exists():
        raise FileNotFoundError(
            f"Missing {path}. Complete Day 1 ingestion first: "
            r".\.venv\Scripts\python.exe -m src.ingest"
        )
    records: list[dict] = []
    with path.open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, 1):
            if not line.strip():
                continue
            record = json.loads(line)
            required = ("chunk_id", "title", "source_url", "page", "text")
            if not all(record.get(key) for key in required):
                raise ValueError(f"Invalid chunk at {path}:{line_number}; missing metadata")
            records.append(record)
    if not records:
        raise ValueError(f"No chunks found in {path}")
    if len({r['chunk_id'] for r in records}) != len(records):
        raise ValueError("Duplicate chunk IDs found; rerun Day 1 ingestion")
    return records


def document_fingerprint(chunks: list[dict]) -> str:
    """Bind the saved vector index to exactly these source chunks and their order."""
    digest = hashlib.sha256()
    for record in chunks:
        row = {key: record[key] for key in ("chunk_id", "title", "source_url", "page", "text")}
        digest.update(json.dumps(row, sort_keys=True, ensure_ascii=False).encode("utf-8"))
        digest.update(b"\n")
    return digest.hexdigest()


def normalize_rows(vectors: np.ndarray) -> np.ndarray:
    """L2 normalize embeddings for cosine similarity; reject zero/invalid values."""
    array = np.asarray(vectors, dtype=np.float32)
    if array.ndim != 2 or array.shape[0] == 0 or array.shape[1] == 0:
        raise ValueError("Expected a nonempty 2D embeddings matrix")
    lengths = np.linalg.norm(array, axis=1, keepdims=True)
    if not np.all(np.isfinite(array)) or not np.all(np.isfinite(lengths)) or np.any(lengths == 0):
        raise ValueError("Embedding vectors must be finite and nonzero")
    return array / lengths


def rank_documents(index_vectors: np.ndarray, query_vector: np.ndarray, k: int = 3) -> list[tuple[int, float]]:
    """Return (chunk position, cosine score), ordered highest first."""
    if k < 1:
        raise ValueError("k must be >= 1")
    matrix = normalize_rows(index_vectors)
    query = normalize_rows(np.asarray(query_vector, dtype=np.float32).reshape(1, -1))[0]
    if matrix.shape[1] != query.shape[0]:
        raise ValueError("Query embedding dimension does not match index")
    scores = matrix @ query
    order = np.argsort(-scores, kind="stable")[:k]
    return [(int(i), float(scores[i])) for i in order]


def load_index(chunks: list[dict], index_path: Path = INDEX_FILE,
               meta_path: Path = INDEX_META_FILE) -> np.ndarray:
    if not index_path.exists() or not meta_path.exists():
        raise FileNotFoundError("No vector index yet. Run: python -m src.retrieval build")
    with meta_path.open("r", encoding="utf-8") as handle:
        meta = json.load(handle)
    if meta.get("model") != MODEL_NAME or meta.get("fingerprint") != document_fingerprint(chunks):
        raise ValueError("Source chunks/model have changed. Rebuild: python -m src.retrieval build")
    matrix = np.load(index_path, allow_pickle=False)
    if matrix.ndim != 2 or matrix.shape[0] != len(chunks) or matrix.shape[1] != meta.get("dimensions"):
        raise ValueError("Saved vectors do not match source chunks. Rebuild the index")
    return normalize_rows(matrix)


def get_embedder():
    # Lazy import so tests don't download any model and no model is loaded until needed.
    from fastembed import TextEmbedding
    MODEL_CACHE.mkdir(parents=True, exist_ok=True)
    return TextEmbedding(model_name=MODEL_NAME, cache_dir=str(MODEL_CACHE), threads=2)


def build_index() -> None:
    chunks = load_chunks()
    print(f"Creating semantic embeddings for {len(chunks)} existing Day 1 chunks.")
    print("Embedding model: BAAI/bge-small-en-v1.5 (CPU, no API key).")
    print("The FIRST run downloads the model; later runs use the saved local cache.")
    embedder = get_embedder()
    texts = [record["text"] for record in chunks]
    vectors = normalize_rows(np.asarray(list(embedder.passage_embed(texts, batch_size=16)), dtype=np.float32))
    if vectors.shape[0] != len(chunks):
        raise RuntimeError("Incomplete embedding output; vector index was not saved")
    PROCESSED.mkdir(parents=True, exist_ok=True)
    # Save data first, then write metadata after success. On failure, metadata won't match.
    temporary_index = INDEX_FILE.with_suffix(".tmp.npy")
    np.save(temporary_index, vectors)
    temporary_index.replace(INDEX_FILE)
    metadata = {
        "model": MODEL_NAME,
        "fingerprint": document_fingerprint(chunks),
        "count": len(chunks),
        "dimensions": int(vectors.shape[1]),
        "distance": "cosine",
    }
    temporary_meta = INDEX_META_FILE.with_suffix(".tmp.json")
    temporary_meta.write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    temporary_meta.replace(INDEX_META_FILE)
    print(f"\nDAY 2 INDEX READY: {len(chunks)} chunks x {vectors.shape[1]} dimensions.")
    print(f"Saved: {INDEX_FILE}")


def search(query: str, k: int = 3) -> list[dict]:
    if not query.strip():
        raise ValueError("Search question cannot be blank")
    chunks = load_chunks()
    vectors = load_index(chunks)
    embedder = get_embedder()
    query_vector = next(iter(embedder.query_embed([query])))
    results: list[dict] = []
    for position, score in rank_documents(vectors, query_vector, k):
        results.append({"chunk": chunks[position], "similarity": score})
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description="EvidenceIQ: semantic retrieval over NIST documents")
    subparsers = parser.add_subparsers(dest="operation", required=True)
    subparsers.add_parser("build", help="Create the local semantic vector index (once)")
    search_parser = subparsers.add_parser("search", help="Retrieve page-cited passages")
    search_parser.add_argument("question", help="Your natural-language question, in quotes")
    search_parser.add_argument("--top-k", type=int, default=3, help="Number of results (default: 3)")
    args = parser.parse_args()
    try:
        if args.operation == "build":
            build_index()
            return
        matches = search(args.question, k=args.top_k)
        print(f"\nDAY 2 SEMANTIC SEARCH: {args.question}")
        for rank, match in enumerate(matches, start=1):
            row = match["chunk"]
            print(f"\n{rank}. {row['title']} | PDF page {row['page']} | similarity {match['similarity']:.3f}")
            print(f"Source: {row['source_url']}#page={row['page']}")
            print(f"Chunk ID: {row['chunk_id']}")
            print(f"Passage: {row['text'][:650]}{'...' if len(row['text']) > 650 else ''}")
        print("\nDAY 2 SEARCH SUCCESS. These are retrieved excerpts, NOT generated answers.")
    except (FileNotFoundError, ValueError, RuntimeError) as exc:
        parser.exit(2, f"EvidenceIQ setup/index error: {exc}\n")


if __name__ == "__main__":
    main()
