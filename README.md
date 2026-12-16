# EvidenceIQ — Evidence-Grounded AI Research Assistant

A Retrieval-Augmented Generation (RAG) application for intelligent document analysis, AI risk management, and evidence-grounded research.

## Overview

EvidenceIQ combines semantic search, large language models, and page-level source citations to generate traceable answers from authoritative NIST AI governance documents.

The project addresses a key challenge in generative AI: producing reliable, verifiable responses while reducing unsupported claims.

## Key Features

- Automated PDF ingestion and text extraction
- Page-aware document chunking
- Semantic embeddings using BAAI/bge-small-en-v1.5
- 384-dimensional vector representations
- Cosine similarity-based semantic retrieval
- Groq-powered LLM answer generation
- Page-level citations with original source links
- Insufficient-evidence detection
- Interactive Streamlit interface
- Automated testing and structured evaluation
- Responsible AI and evidence-grounded research

## System Architecture

```mermaid
flowchart TD
    A[NIST PDF Documents] --> B[PDF Ingestion]
    B --> C[Page-Aware Chunking]
    C --> D[Embedding Generation]
    D --> E[Semantic Vector Index]
    F[User Question] --> G[Query Embedding]
    G --> H[Cosine Similarity Retrieval]
    E --> H
    H --> I{Sufficient Evidence?}
    I -->|Yes| J[Groq LLM Generation]
    I -->|No| K[Insufficient Evidence Response]
    J --> L[Answer with Page-Level Citations]
    L --> M[Streamlit Interface]
    K --> M
```

## Technology Stack

| Component | Technology |
|---|---|
| Programming | Python |
| AI Architecture | Retrieval-Augmented Generation |
| Embedding Model | BAAI/bge-small-en-v1.5 |
| Embedding Framework | FastEmbed |
| Vector Operations | NumPy |
| Retrieval | Cosine Similarity |
| LLM Integration | Groq |
| PDF Processing | PyPDF |
| Frontend | Streamlit |
| Testing | Python unittest |
| Version Control | Git and GitHub |

## Evaluation Results

| Metric | Result |
|---|---:|
| Source documents | 2 |
| PDF pages | 112 |
| Indexed chunks | 333 |
| Embedding dimensions | 384 |
| Evaluation cases | 10 |
| Passed cases | 10 |
| Evaluation pass rate | 100% |

The evaluation includes domain-specific questions, paraphrased queries, source citations, and out-of-domain questions.

**Important:** The 100% pass rate applies only to the project's defined 10-case evaluation suite and does not represent general-purpose model accuracy.

Evaluation results are available in the [evaluation directory](evaluation/).

## Example

**Question:** What are the four core functions of the NIST AI Risk Management Framework?

**Answer:** GOVERN, MAP, MEASURE, and MANAGE.

**Source:** NIST AI Risk Management Framework 1.0, PDF page 25.

[View original source](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf#page=25)

When sufficiently relevant evidence is unavailable, EvidenceIQ can return an insufficient-evidence response instead of generating an unsupported answer.

## Data Sources

- [NIST AI Risk Management Framework 1.0](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf)
- [NIST Generative AI Profile](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf)

Both documents are publicly available NIST publications.

## Installation and Usage

Clone or download the repository and open the project directory.

### 1. Create a virtual environment

```powershell
py -m venv .venv
```

### 2. Install dependencies

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 3. Ingest source documents

```powershell
.\.venv\Scripts\python.exe -m src.ingest
```

### 4. Build the semantic vector index

```powershell
.\.venv\Scripts\python.exe -m src.retrieval build
```

### 5. Launch the application

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Enter a valid Groq API key in the application sidebar and submit a research question.

The first embedding run downloads the required model. Subsequent runs can reuse the local model cache.

### 6. Run automated tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Project Structure

```text
EvidenceIQ/
├── src/
├── tests/
├── evaluation/
├── data/
├── app.py
├── requirements.txt
├── .gitignore
└── README.md
```

Raw documents, generated embeddings, virtual environments, and environment secrets are excluded from version control. Run ingestion and index construction to regenerate the required data.

## Security and Responsible AI

- Evidence-grounded answer generation
- Traceable document-level and page-level citations
- Insufficient-evidence handling
- API key entry through the application interface
- Public, authoritative document sources

Do not submit confidential or sensitive information to external LLM services.

## Limitations

- Currently limited to two NIST publications.
- Evaluation is based on a small project-specific test suite.
- Retrieval similarity is not a calibrated confidence score.
- PDF extraction may introduce formatting or reading-order errors.
- Citations should be independently verified for critical decisions.
- Cloud-based answer generation requires internet access and a valid API key.
- This is a research prototype, not a production-certified compliance system.

## Future Enhancements

- Expanded document collections
- Hybrid semantic and keyword retrieval
- Advanced retrieval and reranking strategies
- Larger evaluation datasets
- Automated citation verification
- Continuous integration and automated testing
- Containerisation and cloud deployment

## Author

**Saakshi Jatav**

MSc Computer Science (Merit) — University of Greenwich, London

Areas of interest: Artificial Intelligence, Machine Learning, Generative AI, Natural Language Processing, Cybersecurity, and Responsible AI.

[GitHub](https://github.com/SaakshiJatav)

---

Developed as an AI engineering portfolio project focused on evidence-grounded generative AI, semantic retrieval, and responsible AI research.
