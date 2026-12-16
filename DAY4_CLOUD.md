# EvidenceIQ Day 4 — Cloud Lite (NO Ollama)

## Why
Run a real hosted LLM with negligible local model resource use. The retrieval/embeddings from Day 1–3 remain local, and the document evidence gate protects unsupported questions.

## Requirements
- Existing EvidenceIQ with Days 1–4 add-ons (including `src/generate.py`, `src/answer.py`, `src/retrieval.py`).
- Groq Cloud FREE plan: https://console.groq.com/keys
- Internet. Free accounts have per-minute/per-day limits; do not upgrade to a paid plan for this project.
- No new Python packages required, no local LLM to install or download.

## Install
Copy `src` and `tests` from the Cloud Lite ZIP into the existing EvidenceIQ project. Merge folders; nothing existing is overwritten.

## One terminal session only — Windows PowerShell
Create your free API key at https://console.groq.com/keys. Never share the key, screenshot it, paste it in chat, or add it to GitHub.

```powershell
$secret = Read-Host "Paste GROQ API key (hidden)" -AsSecureString
$env:GROQ_API_KEY = [System.Net.NetworkCredential]::new('', $secret).Password
Remove-Variable secret
.\.venv\Scripts\python.exe -m src.cloud_generate check
.\.venv\Scripts\python.exe -m src.cloud_generate ask "What are the four functions of the NIST AI Risk Management Framework?"
.\.venv\Scripts\python.exe -m src.cloud_generate ask "Who won the 2025 FIFA World Cup?"
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

If `generated` appears, the model generated and basic evidence checks accepted it. `extractive_fallback` means the cloud output was rejected and the reliable Day 3 cited answer was used instead. `insufficient_evidence` means no model call was needed. These checks are heuristics, not proof of factual correctness.

## Security / privacy
Cloud provider receives only the question and a short NIST document excerpt. Do not test private documents until you evaluate provider privacy terms. Environment variable only lasts for the terminal session; key is never saved into the project. Never add key to GitHub. After stopping the terminal the key is no longer set.

## Model / provider
Groq-hosted `openai/gpt-oss-20b`. Free plan is rate-limited. Real API calls must be tested from your own account (the included offline tests mock the provider).
