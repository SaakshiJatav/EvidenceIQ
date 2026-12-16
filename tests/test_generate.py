"""Day 4 isolated tests. Does not require Ollama, internet or any model downloads."""
import json
import unittest

from src.generate import answer_with_llm, validate_generated, ollama_generate, OllamaError


def make_match(text=None, *, score=.82):
    if text is None:
        text = "The Core is composed of four functions: GOVERN, MAP, MEASURE, and MANAGE. Each supports responsible AI systems."
    return {"similarity": score, "chunk": {
        "chunk_id": "nist-p025-c01", "title": "NIST AI Risk Management Framework 1.0",
        "source_url": "https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf",
        "page": 25, "text": text}}


class LocalLLMTests(unittest.TestCase):
    Q = "What are the four functions of the NIST AI Risk Management Framework?"

    def test_llm_uses_day3_source_not_just_top_match(self):
        bad = make_match("This cover page describes the NIST AI Risk Management Framework.", score=.98)
        bad["chunk"]["chunk_id"] = "cover"
        bad["chunk"]["page"] = 2
        matches = [bad, make_match()]
        def fake_generate(prompt):
            self.assertIn("GOVERN, MAP, MEASURE, and MANAGE", prompt)
            self.assertIn("PDF PAGE: 25", prompt)
            return json.dumps({"answer": "The four functions are GOVERN, MAP, MEASURE, and MANAGE."})
        response = answer_with_llm(self.Q, retrieve=lambda _q, k: matches, generate=fake_generate)
        self.assertEqual(response["status"], "generated")
        self.assertEqual(response["method"], "local-llm-with-source-gate")
        self.assertTrue(response["llm_used"])
        self.assertEqual(response["citations"][0]["page"], 25)
        self.assertIn("[1]", response["answer"])

    def test_unsupported_question_does_not_call_llm(self):
        def do_not_call(_):
            self.fail("Unsupported request must never call the LLM")
        response = answer_with_llm("Who won the 2025 FIFA World Cup?",
                                   retrieve=lambda q, k: [make_match()], generate=do_not_call)
        self.assertEqual(response["status"], "insufficient_evidence")
        self.assertEqual(response["citations"], [])
        self.assertFalse(response["llm_used"])

    def test_invalid_output_falls_back_to_original_source(self):
        response = answer_with_llm(self.Q, retrieve=lambda q, k: [make_match()],
                                   generate=lambda prompt: "invalid JSON")
        self.assertEqual(response["status"], "extractive_fallback")
        self.assertIn("GOVERN", response["answer"])
        self.assertTrue(response["llm_used"])

    def test_reject_hallucinated_number(self):
        result = validate_generated('{"answer": "The four functions began in 2099."}',
                                    evidence="The four functions are GOVERN, MAP, MEASURE and MANAGE.",
                                    question=self.Q)
        self.assertIsNone(result)

    def test_reject_fabricated_citation(self):
        self.assertIsNone(validate_generated('{"answer":"The four functions are GOVERN, MAP, MEASURE, and MANAGE [2]."}',
                         evidence="four functions: GOVERN MAP MEASURE MANAGE", question=self.Q))

    def test_reject_unrelated_generation(self):
        self.assertIsNone(validate_generated('{"answer":"The European championship was won by Germany yesterday."}',
                         evidence="The four functions are GOVERN MAP MEASURE MANAGE.", question=self.Q))

    def test_reject_empty_question(self):
        with self.assertRaisesRegex(ValueError, "blank"):
            answer_with_llm(" ", retrieve=lambda q,k: [], generate=lambda p: "{}")

    def test_reject_bad_top_k(self):
        with self.assertRaisesRegex(ValueError, "top_k"):
            answer_with_llm(self.Q, top_k=0, retrieve=lambda q,k: [], generate=lambda p: "{}")

    def test_no_retrieved_evidence_abstains(self):
        response = answer_with_llm(self.Q, retrieve=lambda q, k: [], generate=lambda _: self.fail("LLM must not run"))
        self.assertEqual(response["status"], "insufficient_evidence")

    def test_ollama_payload_and_parsing_with_fake_transport(self):
        import unittest.mock as mock
        from src import generate
        with mock.patch.object(generate, "_post_json", return_value={"message": {"content": '{"answer":"hello"}'}}) as fake:
            answer = ollama_generate("hello")
        self.assertEqual(answer, '{"answer":"hello"}')
        self.assertEqual(fake.call_args.args[0], "/api/chat")
        payload = fake.call_args.args[1]
        self.assertIs(payload["think"], False)
        self.assertIs(payload["stream"], False)
        self.assertEqual(payload["model"], "qwen3:0.6b")

    def test_missing_generation_text_is_error(self):
        import unittest.mock as mock
        from src import generate
        with mock.patch.object(generate, "_post_json", return_value={"message": {}}):
            with self.assertRaises(OllamaError):
                ollama_generate("hello")

if __name__ == "__main__":
    unittest.main()
