"""Day 1: download two official NIST PDFs, extract page-linked chunks."""
from __future__ import annotations

import json
import re
from pathlib import Path
from urllib.request import Request, urlopen

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"

DOCUMENTS = [
    {
        "id": "nist-ai-rmf-1-0",
        "title": "NIST AI Risk Management Framework 1.0",
        "filename": "NIST.AI.100-1.pdf",
        "url": "https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf",
    },
    {
        "id": "nist-genai-profile",
        "title": "NIST Generative AI Profile",
        "filename": "NIST.AI.600-1.pdf",
        "url": "https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf",
    },
]


def normalise_text(text: str) -> str:
    """Remove PDF line-break artifacts and collapse whitespace."""
    text = text.replace("\u00ad", "")  # soft hyphens
    return re.sub(r"\s+", " ", text).strip()


def chunk_words(text: str, chunk_size: int = 220, overlap: int = 40) -> list[str]:
    """Word windows with overlap; never combine text from different PDF pages."""
    if not (0 <= overlap < chunk_size):
        raise ValueError("overlap must be smaller than chunk_size")
    words = normalise_text(text).split()
    chunks: list[str] = []
    start = 0
    while start < len(words):
        end = min(start + chunk_size, len(words))
        if 0 < len(words) - end < 35:
            end = len(words)
        chunks.append(" ".join(words[start:end]))
        if end == len(words):
            break
        start = end - overlap
    return chunks


def ensure_pdf(document: dict[str, str]) -> Path:
    RAW.mkdir(parents=True, exist_ok=True)
    path = RAW / document["filename"]
    if path.is_file() and path.stat().st_size > 1_000:
        with path.open("rb") as f:
            if f.read(5) == b"%PDF-":
                print(f"Using existing file: {path.name}")
                return path

    print(f"Downloading: {document['title']}")
    request = Request(document["url"], headers={
        "User-Agent": "Mozilla/5.0 EvidenceIQ educational document retrieval",
        "Accept": "application/pdf",
    })
    try:
        with urlopen(request, timeout=45) as response:
            body = response.read()
    except Exception as exc:
        raise RuntimeError(
            f"Could not download {document['filename']}. "
            f"Download manually from {document['url']} into {RAW} and rerun."
        ) from exc
    if len(body) < 1_000 or not body.startswith(b"%PDF-"):
        raise RuntimeError(f"Unexpected response for {document['filename']}; not a valid PDF")
    path.write_bytes(body)
    return path


def extract_document(document: dict[str, str], pdf_path: Path) -> list[dict]:
    reader = PdfReader(str(pdf_path))
    records: list[dict] = []
    for page_index, page in enumerate(reader.pages, start=1):
        extracted = normalise_text(page.extract_text() or "")
        # Keep short title pages only when there is enough content to retrieve.
        if len(extracted.split()) < 30:
            continue
        for chunk_number, text in enumerate(chunk_words(extracted), start=1):
            records.append({
                "chunk_id": f"{document['id']}-p{page_index:03d}-c{chunk_number:02d}",
                "document_id": document["id"],
                "title": document["title"],
                "source_url": document["url"],
                "page": page_index,
                "text": text,
            })
    print(f"{document['title']}: {len(reader.pages)} pages, {len(records)} chunks")
    if len(records) < 5:
        raise RuntimeError(f"Too little text extracted from {document['filename']}")
    return records


def main() -> None:
    PROCESSED.mkdir(parents=True, exist_ok=True)
    all_records: list[dict] = []
    for document in DOCUMENTS:
        pdf_path = ensure_pdf(document)
        all_records.extend(extract_document(document, pdf_path))

    output = PROCESSED / "chunks.jsonl"
    with output.open("w", encoding="utf-8") as file:
        for record in all_records:
            file.write(json.dumps(record, ensure_ascii=False) + "\n")

    print(f"\nDAY 1 SUCCESS: {len(all_records)} page-linked chunks saved.")
    print(f"Output: {output}")
    sample = all_records[min(3, len(all_records) - 1)]
    print(f"Sample: [{sample['title']}, page {sample['page']}] {sample['text'][:170]}...")
    print("Next milestone: semantic embeddings and retrieval (Day 2).")


if __name__ == "__main__":
    main()
