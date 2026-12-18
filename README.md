# 🧠 EvidenceIQ — Evidence-Grounded AI Research Assistant

### Retrieval-Augmented Generation (RAG) for Intelligent Document Analysis and Responsible AI

**EvidenceIQ** is an end-to-end AI research assistant that combines semantic search, Large Language Models (LLMs), and page-level source citations to generate evidence-grounded answers from authoritative NIST AI governance documents.

The project addresses a key challenge in Generative AI: producing traceable, verifiable responses while reducing unsupported claims.

**Key Results:** 76% Hit@3 across 50 retrieval evaluation questions, 41 automated tests passed, and successful fresh-installation verification.

---

## 🌟 Project Overview

EvidenceIQ enables users to explore complex AI risk management and governance documents through natural language questions.

The system retrieves relevant document passages, evaluates the available evidence, and generates responses supported by source citations.

The project demonstrates practical skills in:

- Generative AI and Large Language Models (LLMs)
- Retrieval-Augmented Generation (RAG)
- Natural Language Processing (NLP)
- Semantic Search and Vector Embeddings
- AI Risk Management and Responsible AI
- LLM API Integration
- Information Retrieval and Evaluation
- Software Testing and Reproducibility

---

## ✨ Key Features

- **Automated PDF Ingestion:** Downloads and processes authoritative NIST documents.
- **Page-Aware Chunking:** Preserves document and PDF page references.
- **Semantic Embeddings:** Uses BAAI/bge-small-en-v1.5 for dense text representations.
- **Vector Search:** Retrieves relevant passages using cosine similarity.
- **LLM Integration:** Generates evidence-grounded responses through Groq.
- **Source Citations:** Provides page-level references and original document links.
- **Evidence Validation:** Applies checks intended to reduce unsupported responses.
- **Insufficient-Evidence Detection:** Can decline questions when relevant supporting evidence is unavailable.
- **Extractive Fallback:** Provides an evidence-based alternative when generated output fails validation.
- **Interactive Dashboard:** Streamlit interface for document-based research.
- **Structured Evaluation:** Measures retrieval performance through quantitative metrics.
- **Automated Testing:** Includes tests for core system components.

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    A[NIST PDF Documents] --> B[PDF Ingestion]
    B --> C[Page-Aware Chunking]
    C --> D[Embedding Generation]
    D --> E[Semantic Vector Index]
    F[User Question] --> G[Query Embedding]
    E --> H[Cosine Similarity Retrieval]
    G --> H
    H --> I{Sufficient Evidence?}
    I -->|Yes| J[Groq LLM Generation]
    J --> K{Evidence Validation}
    K -->|Accepted| L[Answer with Citations]
    K -->|Rejected| M[Extractive Fallback]
    I -->|No| N[Insufficient Evidence Response]
    L --> O[Streamlit Interface]
    M --> O
    N --> O
```

---

## 🛠️ Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| AI Architecture | Retrieval-Augmented Generation |
| Natural Language Processing | Semantic Text Embeddings |
| Embedding Model | BAAI/bge-small-en-v1.5 |
| Embedding Framework | FastEmbed |
| Vector Operations | NumPy |
| Information Retrieval | Cosine Similarity |
| LLM Integration | Groq Cloud API |
| PDF Processing | PyPDF |
| Frontend | Streamlit |
| Automated Testing | Python unittest |
| Version Control | Git, GitHub |

---

## ⚙️ How It Works

1. Download and extract text from official NIST PDF documents.
2. Divide document text into page-aware chunks with associated source metadata.
3. Generate 384-dimensional semantic embeddings.
4. Store embeddings in a local vector index.
5. Convert the user's question into a query embedding.
6. Retrieve relevant passages using cosine similarity.
7. Evaluate whether sufficient supporting evidence is available.
8. Generate an evidence-grounded response using the hosted LLM.
9. Apply validation checks and return source citations or an appropriate fallback response.

---

## 📊 Evaluation Results

### Document Processing and Indexing

| Metric | Result |
|---|---:|
| Source Documents | 2 |
| PDF Pages | 112 |
| Indexed Chunks in Fresh Installation | 223 |
| Embedding Dimensions | 384 |

### Retrieval Evaluation — 50 Questions

An expanded retrieval benchmark was conducted using 50 questions across both NIST source documents.

| Evaluation Metric | Result |
|---|---:|
| Total Evaluation Questions | 50 |
| Hit@1 | 54% (27/50) |
| Hit@3 | 76% (38/50) |
| Mean Reciprocal Rank (MRR@3) | 0.643 |

**Metric Definitions:**

- **Hit@1:** Percentage of questions where the first retrieved chunk matches a reference document and PDF page.
- **Hit@3:** Percentage of questions where at least one of the first three retrieved chunks matches a reference document and PDF page.
- **MRR@3:** Measures how highly the first matching result is ranked within the top three retrieved chunks.

The evaluation uses 25 questions per NIST document and AI-assisted reference page labels.

**Full Evaluation Report:** [50-Question Retrieval Evaluation](evaluation_50.md)

**Evaluation Script:** [evaluate_50.py](evaluate_50.py)

### Functional Evaluation

| Metric | Result |
|---|---:|
| Project-Defined Evaluation Cases | 10 |
| Passed Cases | 10 |
| Evaluation Pass Rate | 100% |

The smaller functional evaluation includes domain-specific questions, paraphrased queries, source citations, and out-of-domain questions.

These results belong to the earlier functional evaluation and are separate from the expanded retrieval benchmark.

**Evaluation Records:**

- [Initial Evaluation Results](evaluation/day5_initial_results.json)
- [Final Functional Evaluation Results](evaluation/day5_results.json)

### Evaluation Limitations

The reported metrics represent internal project evaluation results.

The 50-question benchmark measures document and page retrieval. It does not measure generated-answer accuracy, independent real-world performance, or generalisation to unseen documents.

Reference page labels are selective, and additional pages may contain relevant supporting evidence.

The 100% functional evaluation pass rate applies only to the defined 10-case evaluation suite.

---

## 💬 Example Query

**Question:**

What are the four core functions of the NIST AI Risk Management Framework?

**Answer:**

GOVERN, MAP, MEASURE, and MANAGE.

**Source:** NIST AI Risk Management Framework 1.0, PDF page 25.

[View Original Source](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf#page=25)

When sufficiently relevant evidence is unavailable, EvidenceIQ can return an insufficient-evidence response instead of generating an unsupported answer.

---

## 📚 Data Sources

EvidenceIQ uses two publicly available NIST publications:

- [NIST AI Risk Management Framework 1.0 — AI 100-1](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf)
- [NIST Generative AI Profile — AI 600-1](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf)

These documents provide authoritative source material covering AI governance, trustworthiness, risk management, and Generative AI risks.

Source documents are downloaded during the ingestion process.

---

## 📁 Project Structure

| File or Directory | Purpose |
|---|---|
| `app.py` | Streamlit application |
| `src/ingest.py` | PDF ingestion and chunking |
| `src/retrieval.py` | Embedding generation and semantic retrieval |
| `src/answer.py` | Evidence-based answer processing |
| `src/generate.py` | LLM generation and validation |
| `src/cloud_generate.py` | Groq API integration |
| `src/evaluate.py` | Evaluation utilities |
| `src/evaluate_extended.py` | Extended evaluation utilities |
| `evaluate_50.py` | 50-question retrieval benchmark |
| `evaluation_50.md` | Detailed retrieval evaluation report |
| `evaluation/` | Functional evaluation results |
| `tests/` | Automated test suite |
| `data/` | Locally generated document and index data |
| `requirements.txt` | Project dependencies |
| `.gitignore` | Version control exclusions |
| `README.md` | Project documentation |

Raw documents, generated embeddings, virtual environments, caches, and environment secrets are excluded from version control.

---

## 📸 Application Screenshots

### 🖥️ Interactive Research Dashboard

![Research Dashboard](screenshots/evidenceiq-dashboard.png)

### 🧠 AI-Generated Answer

![AI-Generated Answer](screenshots/evidenceiq-generated-answer.png)

### 🔎 Page-Level Source Citations

![Source Citations](screenshots/evidenceiq-source-citations.png)

### 🛡️ Insufficient-Evidence Detection

![Insufficient-Evidence Detection](screenshots/evidenceiq-insufficient-evidence.png)

---

## 🚀 Installation and Usage

### 1. Clone the Repository

```bash
git clone https://github.com/SaakshiJatav/EvidenceIQ.git
cd EvidenceIQ
```

Alternatively, download and extract the repository ZIP file from GitHub.

### 2. Create a Virtual Environment

On Windows PowerShell:

```powershell
py -m venv .venv
```

### 3. Install Dependencies

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 4. Ingest Source Documents

```powershell
.\.venv\Scripts\python.exe -m src.ingest
```

### 5. Build the Semantic Vector Index

```powershell
.\.venv\Scripts\python.exe -m src.retrieval build
```

The first embedding run downloads the required model. Subsequent runs can reuse the local model cache.

### 6. Launch the Application

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open the application at:

[http://localhost:8501](http://localhost:8501)

Enter a valid Groq API key in the application sidebar and submit a research question.

API keys can be obtained from the [Groq Console](https://console.groq.com/keys).

Cloud-based answer generation requires internet access and a valid API key. No locally hosted LLM or dedicated GPU is required.

---

## 🧪 Automated Testing and Reproducibility

Run the automated test suite:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

**Latest Test Result: 41 automated tests passed.**

The test suite covers core components including document ingestion, semantic retrieval, evidence-based answering, and generation-related functionality.

### Run the Retrieval Benchmark

After downloading the documents and building the index:

```powershell
.\.venv\Scripts\python.exe evaluate_50.py
```

The benchmark generates the `evaluation_50.md` report.

A Groq API key is not required for this retrieval-only evaluation.

### Fresh Installation Verification

The project was tested using a freshly downloaded GitHub repository in a separate Python environment.

Verification included:

- Successful dependency installation.
- Document ingestion.
- Semantic vector index reconstruction.
- Automated test execution.
- Streamlit application launch.
- Supported and unsupported question testing.
- Execution of the expanded 50-question retrieval benchmark.

---

## 🔒 Security and Responsible AI

- API credentials must never be committed to GitHub.
- Document embeddings and retrieval are processed locally.
- Cloud generation sends the question and selected evidence to the hosted LLM provider.
- Evidence validation and fallback mechanisms are intended to reduce unsupported responses.
- Generated responses include source references where available.
- Sensitive or confidential documents should not be submitted without evaluating the provider's privacy and data-handling policies.

EvidenceIQ is a research and technical demonstration project. Its responses should be verified against the original source documents before being used for critical decisions.

---

## ⚠️ Current Limitations

- The current document corpus is limited to two NIST publications.
- Retrieval performance depends on embedding quality and document chunking.
- PDF extraction may not fully preserve complex tables, diagrams, or formatting.
- LLM generation depends on external API availability and rate limits.
- Evidence checks are heuristic and do not guarantee factual correctness.
- Larger independent evaluations are needed to establish generalisation and answer-level reliability.

---

## 🔮 Future Enhancements

- Hybrid retrieval combining semantic and keyword search.
- Cross-encoder reranking for improved retrieval relevance.
- Support for additional document collections.
- Expanded independent retrieval and answer-quality benchmarks.
- Advanced citation verification.
- Cloud deployment and scalable document indexing.

These are potential future improvements and are not claimed as implemented features.

---

## 👩‍💻 Author

### Saakshi Jatav

- [GitHub](https://github.com/SaakshiJatav)
- [LinkedIn](https://www.linkedin.com/in/saakshi-jatav)

---

*Developed as a practical application of Generative AI, Retrieval-Augmented Generation, Natural Language Processing, Information Retrieval, and Responsible AI.*
