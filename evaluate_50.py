"""EvidenceIQ page retrieval benchmark. Run from repo root with python evaluate_50.py.
Gold pages are one-based PDF positions including covers. A hit is any listed
document/page in the first k ranked chunks. Never scores generated answers.
"""
from pathlib import Path
import sys
import hashlib
import os

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT))
os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

RMF = """3 How does NIST plan to update the risk framework over time?
7,47 Is adoption of the AI risk framework voluntary across sectors?
10 Why can third-party hardware and data make measuring AI risk harder?
11 Why does inscrutability complicate risk measurement?
12 Does the framework prescribe how much risk an organisation should tolerate?
13 What is residual risk after treatment?
15 Which lifecycle dimensions does the OECD-based AI diagram show?
17,8 Which characteristics make an AI system trustworthy?
17 How can protecting privacy reduce model accuracy?
18 What counts as validation for an intended use?
19 What conditions should accuracy test sets represent?
20 How does resilience differ from security?
21 How does explainability relate to the mechanisms behind a system?
22 How can data minimisation technologies enhance privacy?
23 Which three categories of bias does NIST identify?
25,8 Which four functions form the AI RMF core?
27,26 Why is GOVERN considered a cross-cutting function?
28 What mechanisms does GOVERN recommend for inventorying AI systems?
29 How should external feedback be integrated into system design?
30 How does MAP inform a go or no-go decision?
32 What does MAP require for human oversight processes?
34 Who besides the original developers should assess a system?
36 How can impacted communities appeal AI outcomes under MEASURE?
37 What does MANAGE say about monitoring pre-trained models?
38 How do temporal profiles describe current and target states?"""

GEN = """5 What is the relationship between the generative AI profile and the AI RMF?
6,51 What four themes emerged from the generative AI working group?
10,8 What is confabulation in a generative system?
11 How can memorised training data create privacy problems?
12 Why do carbon emissions vary across model training and inference?
12,13 How does homogenisation reduce the diversity of generated outputs?
13 What can go wrong when training relies too heavily on synthetic examples?
13,8 How might automation bias affect reliance on generated content?
14 How can synthetic content enable impersonation?
15 What distinguishes direct from indirect prompt injection?
15 How can poisoning affect the integrity of training data?
15 How could memorised output create intellectual property concerns?
21 What should organisations consider when retiring a generative AI system?
25 How should an organisation assess supplier risk for generative AI?
26 How should incident response plans account for third-party generative AI technologies?
31 What exercises involving chaos testing can expose system risks?
34 How should consent for future data use be considered?
35 Which purpose-built environment is suggested for empirical testing?
37 How should the reliability of watermarking be measured?
38 What instructions for annotators and red teams should be documented?
40 What limitations of fairness benchmarks should teams record?
41 Why measure the ratio of synthetic to non-synthetic training data?
48 When should a poorly performing pre-trained model be retrained or retired?
55,56 How can content provenance help trace the origin of media?
57 How does incident sharing help trace harmful outcomes?"""


def cases():
    for doc, questions in [('100-1', RMF), ('600-1', GEN)]:
        for row in questions.splitlines():
            pages, question = row.split(' ', 1)
            yield doc, tuple(map(int, pages.split(','))), question


def run(r):
    items = list(cases())
    assert len(items) == len(set(q for _, _, q in items)) == 50
    chunks = r.load_chunks()
    index = r.load_index(chunks)
    print(f'Index verified: {index.shape}. Running 50 queries...', flush=True)
    model = r.get_embedder()
    scores, rows = [], []
    for start in range(0, 50, 5):
        batch = items[start:start+5]
        vectors = list(model.query_embed([q for _, _, q in batch]))
        if len(vectors) != len(batch):
            raise RuntimeError('Incomplete query batch')
        for (doc, pages, q), v in zip(batch, vectors):
            hits = []
            for i, _ in r.rank_documents(index, v, 3):
                c = chunks[i]
                source = next(d for d in ('100-1','600-1') if d in c['source_url'])
                hits.append((source, int(c['page'])))
            rank = next((j for j,(d,p) in enumerate(hits,1) if d == doc and p in pages), 0)
            scores.append(rank)
            refs = ', '.join(f'{d} p{p}' for d,p in hits)
            rows.append(f"| {len(scores)} | {q} | {doc} p{','.join(map(str,pages))} | {refs} | {rank or 'miss'} |")
        print(f'{len(scores)}/50 processed', flush=True)
    top1 = scores.count(1)
    top3 = sum(bool(x) for x in scores)
    mrr = sum(1/x for x in scores if x)/50
    summary = f'Hit@1 {top1}/50 ({top1*2}%) | Hit@3 {top3}/50 ({top3*2}%) | MRR@3 {mrr:.3f}'
    header = f"""# EvidenceIQ retrieval evaluation

**{summary}**

25 questions per NIST document. A hit requires the correct document and a listed PDF page among the first k ranked chunks. Pages start at 1 with the cover. Repeated pages retain their chunk ranks. MRR@3 averages reciprocal first-hit ranks, with zero for misses.

These AI-assisted reference labels are selective. Other pages may also support an answer. This internal check measures retrieval only. It does not assess generated answers, unsupported questions or generalisation to new documents.

Sources [AI 100-1](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf) and [AI 600-1](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf).

Model `{r.MODEL_NAME}` • {len(chunks)} chunks • {index.shape[1]} dimensions

Corpus SHA-256 `{r.document_fingerprint(chunks)}`

Benchmark SHA-256 `{hashlib.sha256((RMF+GEN).encode()).hexdigest()}`

After building the index, run `python evaluate_50.py` from the repository root.

| # | Question | Reference | Retrieved chunks in order | First hit |
|---:|---|---|---|---:|
"""
    result = header + '\n'.join(rows) + '\n'
    path = ROOT / 'evaluation_50.md'
    if path.exists() and path.read_text(encoding='utf-8') != result:
        path = ROOT / ('evaluation_50_' + hashlib.sha256(result.encode()).hexdigest()[:10] + '.md')
    if not path.exists():
        with path.open('x', encoding='utf-8') as f:
            f.write(result)
    print(summary)
    print('Saved', path.name)
    return scores


if __name__ == '__main__':
    from src import retrieval
    run(retrieval)
