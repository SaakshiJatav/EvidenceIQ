"""Offline Cloud Lite tests. Never sends real API requests."""
import json
import os
import unittest
from unittest.mock import patch
from src import cloud_generate


def fake_match():
    return {"similarity": 0.92, "chunk": {
        "chunk_id": "nist-p025-c01", "title": "NIST AI Risk Management Framework 1.0",
        "source_url": "https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf", "page": 25,
        "text": "The Core is composed of four functions: GOVERN, MAP, MEASURE, and MANAGE."
    }}

class CloudLiteTests(unittest.TestCase):
    def test_missing_key_is_clear(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaisesRegex(cloud_generate.CloudAPIError, "Missing GROQ_API_KEY"):
                cloud_generate.api_key()

    def test_valid_key_is_used_without_printing(self):
        with patch.dict(os.environ, {"GROQ_API_KEY": "test_fake_key"}):
            self.assertEqual(cloud_generate.api_key(), "test_fake_key")

    def test_api_payload_schema_and_model(self):
        answer = '{"answer":"The four functions are GOVERN, MAP, MEASURE, and MANAGE."}'
        with patch.object(cloud_generate, "request_json", return_value={"choices": [{"message": {"content": answer}}]}) as request:
            response = cloud_generate.cloud_generate("QUESTION: What four functions?")
        self.assertEqual(response, answer)
        self.assertEqual(request.call_args.args[0], "/chat/completions")
        payload = request.call_args.kwargs["payload"]
        self.assertEqual(payload["model"], "openai/gpt-oss-20b")
        self.assertTrue(payload["response_format"]["json_schema"]["strict"])

    def test_model_check_from_fake_model_listing(self):
        with patch.object(cloud_generate, "request_json", return_value={"data": [{"id": "openai/gpt-oss-20b"}]}):
            self.assertIn("CLOUD LLM READY", cloud_generate.check_model())

    def test_missing_model_is_handled(self):
        with patch.object(cloud_generate, "request_json", return_value={"data": []}):
            with self.assertRaises(cloud_generate.CloudAPIError):
                cloud_generate.check_model()

    def test_unsupported_question_never_calls_cloud(self):
        from src import generate
        with patch.object(generate, "search", return_value=[fake_match()]):
            with patch.object(cloud_generate, "cloud_generate", side_effect=AssertionError("no cloud call")):
                response = cloud_generate.ask("Who won the 2025 FIFA World Cup?")
        self.assertEqual(response["status"], "insufficient_evidence")
        self.assertFalse(response["llm_used"])

    def test_cloud_generation_with_mock_retriever(self):
        from src import generate
        raw = '{"answer":"The four functions are GOVERN, MAP, MEASURE, and MANAGE."}'
        with patch.object(generate, "search", return_value=[fake_match()]):
            with patch.object(cloud_generate, "cloud_generate", return_value=raw):
                response = cloud_generate.ask("What are the four functions of the NIST AI Risk Management Framework?")
        self.assertEqual(response["status"], "generated")
        self.assertEqual(response["method"], "cloud-llm-with-source-gate")
        self.assertEqual(response["citations"][0]["page"], 25)

    def test_malformed_completion_is_error(self):
        with patch.object(cloud_generate, "request_json", return_value={"choices": [{"message": {}}]}):
            with self.assertRaises(cloud_generate.CloudAPIError):
                cloud_generate.cloud_generate("Q")

if __name__ == "__main__":
    unittest.main()
