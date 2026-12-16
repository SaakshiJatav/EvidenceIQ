"""Day 2 deterministic tests: never require internet or download a model."""
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np

from src.retrieval import (document_fingerprint, load_chunks, load_index,
                           normalize_rows, rank_documents, MODEL_NAME)


class SemanticRetrievalTests(unittest.TestCase):
    def setUp(self):
        self.records = [
            {"chunk_id": "a", "title": "Doc A", "source_url": "https://example.org/a.pdf", "page": 2, "text": "govern AI risk"},
            {"chunk_id": "b", "title": "Doc B", "source_url": "https://example.org/b.pdf", "page": 3, "text": "mitigate harms"},
        ]

    def test_unit_normalization(self):
        output = normalize_rows(np.array([[3, 4]], dtype=np.float32))
        np.testing.assert_allclose(output[0], [0.6, 0.8], atol=1e-6)

    def test_ranking(self):
        vectors = np.array([[1, 0], [0, 1], [-1, 0]], dtype=np.float32)
        results = rank_documents(vectors, np.array([0.9, 0.1]), k=2)
        self.assertEqual([position for position, _ in results], [0, 1])

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            normalize_rows(np.array([[0, 0]]))
        with self.assertRaises(ValueError):
            rank_documents(np.array([[1, 0]]), np.array([1, 0]), k=0)

    def test_fingerprint_changes_with_text(self):
        before = document_fingerprint(self.records)
        changed = [dict(row) for row in self.records]
        changed[0]["text"] = "different passage"
        self.assertNotEqual(before, document_fingerprint(changed))

    def test_reads_chunks_and_rejects_bad_chunks(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "chunks.jsonl"
            with path.open("w", encoding="utf-8") as f:
                for row in self.records:
                    f.write(json.dumps(row) + "\n")
            self.assertEqual(len(load_chunks(path)), 2)
            path.write_text(json.dumps({"chunk_id": "bad"}), encoding="utf-8")
            with self.assertRaises(ValueError):
                load_chunks(path)

    def test_detects_stale_index(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            vectors_path = folder / "embeddings.npy"
            meta_path = folder / "embeddings_meta.json"
            np.save(vectors_path, np.array([[1, 0], [0, 1]], dtype=np.float32))
            meta_path.write_text(json.dumps({
                "model": MODEL_NAME,
                "fingerprint": document_fingerprint(self.records),
                "dimensions": 2,
            }), encoding="utf-8")
            self.assertEqual(load_index(self.records, vectors_path, meta_path).shape, (2, 2))
            changed = [dict(row) for row in self.records]
            changed[0]["text"] = "changed"
            with self.assertRaisesRegex(ValueError, "Rebuild"):
                load_index(changed, vectors_path, meta_path)


if __name__ == "__main__":
    unittest.main()
