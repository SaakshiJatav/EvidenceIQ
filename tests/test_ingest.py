"""No extra test package needed; run with built-in unittest."""
import unittest
from src.ingest import chunk_words, normalise_text


class IngestionTests(unittest.TestCase):
    def test_normalise_text(self):
        self.assertEqual(normalise_text("hello  \n world"), "hello world")

    def test_small_document(self):
        self.assertEqual(chunk_words("a b c", 10, 2), ["a b c"])

    def test_chunks_overlap(self):
        words = [str(i) for i in range(500)]
        chunks = chunk_words(" ".join(words), chunk_size=220, overlap=40)
        self.assertGreaterEqual(len(chunks), 3)
        self.assertEqual(chunks[0].split()[-40:], chunks[1].split()[:40])
        self.assertEqual(chunks[1].split()[-40:], chunks[2].split()[:40])

    def test_bad_overlap(self):
        with self.assertRaises(ValueError):
            chunk_words("hello", chunk_size=10, overlap=10)


if __name__ == "__main__":
    unittest.main()
