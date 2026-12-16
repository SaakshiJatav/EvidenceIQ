import json
from pathlib import Path
from getpass import getpass
import os
from src.cloud_generate import ask

CASES = [
    ("What are the four functions of the NIST AI Risk Management Framework?", ["govern", "map", "measure", "manage"]),
    ("List the four core functions of the NIST AI RMF.", ["govern", "map", "measure", "manage"]),
    ("What is the capital of France?", []),
    ("Who won the 2025 FIFA World Cup?", []),
    ("What is the current price of Bitcoin?", []),
]

def main():
    if not os.environ.get("GROQ_API_KEY"):
        os.environ["GROQ_API_KEY"] = getpass("Paste Groq API key: ").strip()

    results = []
    for question, expected in CASES:
        result = ask(question)
        answer = result["answer"].lower()
        status = result["status"]
        citations = result.get("citations", [])

        if expected:
            passed = (
                status == "generated"
                and all(word in answer for word in expected)
                and bool(citations)
                and result.get("llm_used") is True
            )
        else:
            passed = (
                status == "insufficient_evidence"
                and not result.get("llm_used")
            )

        results.append({
            "question": question,
            "status": status,
            "passed": passed,
            "answer": result["answer"],
            "citations": citations,
        })
        print(f"{'PASS' if passed else 'FAIL'}: {question}")

    total = len(results)
    passed = sum(r["passed"] for r in results)
    report = {
        "total": total,
        "passed": passed,
        "pass_rate": round(passed / total * 100, 2),
        "results": results,
    }
    Path("evaluation").mkdir(exist_ok=True)
    Path("evaluation/day5_results.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8"
    )
    print(f"\nEvaluation: {passed}/{total} passed")
    print(f"Pass rate: {report['pass_rate']}%")
    print("Report saved: evaluation/day5_results.json")

if __name__ == "__main__":
    main()
