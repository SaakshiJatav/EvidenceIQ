"""Fast Day 3 offline tests; no model downloads and no network."""
import unittest
from src.answer import ask, compose_answer, extract_enumerated_functions, overlap, sentences, tokens


def sample(text: str, score: float = 0.83, page: int = 25, key: str = "chunk-a") -> dict:
    return {"similarity": score, "chunk": {
        "chunk_id": key,
        "title": "NIST AI Risk Management Framework 1.0",
        "source_url": "https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf",
        "page": page,
        "text": text,
    }}


class SourceGroundedAnswerTests(unittest.TestCase):
    def test_plural_words_and_stopwords(self):
        self.assertIn("function", tokens("the four functions"))
        self.assertNotIn("the", tokens("the four functions"))

    def test_sentence_extraction_retains_source(self):
        self.assertEqual(sentences("AI helps. The function GOVERN manages risk."),
                         ["The function GOVERN manages risk."])

    def test_overlap(self):
        ratio, shared = overlap("AI risk framework", "The AI risk framework was published.")
        self.assertEqual(ratio, 1.0)
        self.assertEqual(shared, 3)

    def test_extract_actual_four_functions_from_source(self):
        source = "The Core is composed of four functions: GOVERN, MAP, MEASURE, and MANAGE. Each supports trust."
        answer = extract_enumerated_functions("What are the four functions of the NIST AI RMF?", source)
        self.assertEqual(answer, "The four functions are GOVERN, MAP, MEASURE, and MANAGE.")

    def test_does_not_invent_functions(self):
        self.assertIsNone(extract_enumerated_functions("What are the four functions?", "The paper lists three principles: OPEN, FAIR and SAFE."))

    def test_factual_answer_has_exact_pdf_page(self):
        source = "The Core is composed of four functions: GOVERN, MAP, MEASURE, and MANAGE. Each of these functions has subcategories."
        response = compose_answer("What are the four functions of the NIST AI Risk Management Framework?", [
            sample("The document contains a NIST AI Framework reference and publication details.", 0.95, 2, "cover"),
            sample(source, 0.80, 25, "source"),
        ])
        self.assertEqual(response["status"], "answered")
        self.assertIn("GOVERN, MAP, MEASURE, and MANAGE", response["answer"])
        self.assertEqual(response["citations"][0]["page"], 25)
        self.assertEqual(response["citations"][0]["chunk_id"], "source")
        self.assertTrue(response["citations"][0]["url"].endswith("#page=25"))

    def test_unsupported_question_abstains(self):
        response = compose_answer("Who won the 2025 FIFA World Cup?", [
            sample("The NIST AI Risk Management Framework outlines governance and risk measurement.", 0.62)
        ])
        self.assertEqual(response["status"], "insufficient_evidence")
        self.assertEqual(response["citations"], [])

    def test_extracts_verbatim_evidence_with_citation(self):
        passage = "The NIST AI Risk Management Framework is a voluntary framework for managing AI risk in organisations."
        response = compose_answer("What is the NIST AI Risk Management Framework?", [sample(passage)])
        self.assertEqual(response["status"], "evidence_found")
        self.assertIn(passage, response["answer"])
        self.assertEqual(response["citations"][0]["page"], 25)

    def test_blank_question_rejected(self):
        with self.assertRaisesRegex(ValueError, "blank"):
            compose_answer("  ", [])

    def test_no_matches_abstains(self):
        self.assertEqual(compose_answer("What is AI risk?", [])["status"], "insufficient_evidence")

    def test_ask_reuses_existing_retriever(self):
        def existing_search(question, k):
            self.assertEqual(k, 7)
            return [sample("The Core is composed of four functions: GOVERN, MAP, MEASURE, and MANAGE.")]
        response = ask("What are the four functions?", top_k=7, retrieve=existing_search)
        self.assertEqual(response["status"], "answered")

    def test_reject_malformed_match(self):
        response = compose_answer("What are the four functions?", [{"chunk": {}, "similarity": 1.0}])
        self.assertEqual(response["status"], "insufficient_evidence")

if __name__ == "__main__":
    unittest.main()
