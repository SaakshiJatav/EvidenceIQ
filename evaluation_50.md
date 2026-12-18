# EvidenceIQ retrieval evaluation

**Hit@1 27/50 (54%) | Hit@3 38/50 (76%) | MRR@3 0.643**

25 questions per NIST document. A hit requires the correct document and a listed PDF page among the first k ranked chunks. Pages start at 1 with the cover. Repeated pages retain their chunk ranks. MRR@3 averages reciprocal first-hit ranks, with zero for misses.

These AI-assisted reference labels are selective. Other pages may also support an answer. This internal check measures retrieval only. It does not assess generated answers, unsupported questions or generalisation to new documents.

Sources [AI 100-1](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf) and [AI 600-1](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf).

Model `BAAI/bge-small-en-v1.5` • 223 chunks • 384 dimensions

Corpus SHA-256 `39036662ac1f2415e70b26d3c1976aa986ce72c4f993d50830eb8f3b51f27932`

Benchmark SHA-256 `ef49b3f0a093d9d57466a61bc08c3ee8413adfd48e3faadf9c6db6f9b2748a11`

After building the index, run `python evaluate_50.py` from the repository root.

| # | Question | Reference | Retrieved chunks in order | First hit |
|---:|---|---|---|---:|
| 1 | How does NIST plan to update the risk framework over time? | 100-1 p3 | 100-1 p3, 100-1 p7, 100-1 p47 | 1 |
| 2 | Is adoption of the AI risk framework voluntary across sectors? | 100-1 p7,47 | 100-1 p4, 600-1 p5, 100-1 p47 | 3 |
| 3 | Why can third-party hardware and data make measuring AI risk harder? | 100-1 p10 | 100-1 p10, 100-1 p43, 100-1 p4 | 1 |
| 4 | Why does inscrutability complicate risk measurement? | 100-1 p11 | 100-1 p11, 100-1 p33, 100-1 p11 | 1 |
| 5 | Does the framework prescribe how much risk an organisation should tolerate? | 100-1 p12 | 100-1 p12, 100-1 p12, 100-1 p47 | 1 |
| 6 | What is residual risk after treatment? | 100-1 p13 | 100-1 p13, 100-1 p36, 600-1 p6 | 1 |
| 7 | Which lifecycle dimensions does the OECD-based AI diagram show? | 100-1 p15 | 100-1 p15, 100-1 p5, 100-1 p14 | 1 |
| 8 | Which characteristics make an AI system trustworthy? | 100-1 p17,8 | 100-1 p5, 100-1 p17, 100-1 p18 | 2 |
| 9 | How can protecting privacy reduce model accuracy? | 100-1 p17 | 600-1 p11, 100-1 p22, 600-1 p34 | miss |
| 10 | What counts as validation for an intended use? | 100-1 p18 | 100-1 p19, 100-1 p19, 600-1 p43 | miss |
| 11 | What conditions should accuracy test sets represent? | 100-1 p19 | 100-1 p19, 100-1 p19, 100-1 p34 | 1 |
| 12 | How does resilience differ from security? | 100-1 p20 | 100-1 p20, 100-1 p20, 100-1 p19 | 1 |
| 13 | How does explainability relate to the mechanisms behind a system? | 100-1 p21 | 100-1 p21, 100-1 p22, 100-1 p20 | 1 |
| 14 | How can data minimisation technologies enhance privacy? | 100-1 p22 | 100-1 p22, 600-1 p34, 100-1 p22 | 1 |
| 15 | Which three categories of bias does NIST identify? | 100-1 p23 | 100-1 p23, 100-1 p34, 600-1 p40 | 1 |
| 16 | Which four functions form the AI RMF core? | 100-1 p25,8 | 100-1 p25, 100-1 p47, 600-1 p5 | 1 |
| 17 | Why is GOVERN considered a cross-cutting function? | 100-1 p27,26 | 100-1 p26, 100-1 p27, 100-1 p27 | 1 |
| 18 | What mechanisms does GOVERN recommend for inventorying AI systems? | 100-1 p28 | 100-1 p29, 100-1 p37, 100-1 p4 | miss |
| 19 | How should external feedback be integrated into system design? | 100-1 p29 | 600-1 p53, 600-1 p56, 600-1 p56 | miss |
| 20 | How does MAP inform a go or no-go decision? | 100-1 p30 | 100-1 p30, 100-1 p30, 100-1 p35 | 1 |
| 21 | What does MAP require for human oversight processes? | 100-1 p32 | 600-1 p38, 100-1 p31, 100-1 p32 | 3 |
| 22 | Who besides the original developers should assess a system? | 100-1 p34 | 600-1 p33, 100-1 p40, 100-1 p41 | miss |
| 23 | How can impacted communities appeal AI outcomes under MEASURE? | 100-1 p36 | 100-1 p42, 100-1 p36, 600-1 p43 | 2 |
| 24 | What does MANAGE say about monitoring pre-trained models? | 100-1 p37 | 600-1 p47, 100-1 p37, 100-1 p43 | 2 |
| 25 | How do temporal profiles describe current and target states? | 100-1 p38 | 100-1 p38, 100-1 p35, 100-1 p31 | 1 |
| 26 | What is the relationship between the generative AI profile and the AI RMF? | 600-1 p5 | 600-1 p5, 100-1 p38, 100-1 p47 | 1 |
| 27 | What four themes emerged from the generative AI working group? | 600-1 p6,51 | 100-1 p31, 600-1 p27, 600-1 p5 | miss |
| 28 | What is confabulation in a generative system? | 600-1 p10,8 | 600-1 p10, 600-1 p10, 600-1 p10 | 1 |
| 29 | How can memorised training data create privacy problems? | 600-1 p11 | 600-1 p11, 600-1 p34, 600-1 p39 | 1 |
| 30 | Why do carbon emissions vary across model training and inference? | 600-1 p12 | 600-1 p12, 100-1 p43, 600-1 p41 | 1 |
| 31 | How does homogenisation reduce the diversity of generated outputs? | 600-1 p12,13 | 600-1 p13, 600-1 p12, 600-1 p40 | 1 |
| 32 | What can go wrong when training relies too heavily on synthetic examples? | 600-1 p13 | 100-1 p43, 600-1 p13, 100-1 p43 | 2 |
| 33 | How might automation bias affect reliance on generated content? | 600-1 p13,8 | 600-1 p13, 600-1 p42, 600-1 p43 | 1 |
| 34 | How can synthetic content enable impersonation? | 600-1 p14 | 600-1 p14, 600-1 p43, 600-1 p47 | 1 |
| 35 | What distinguishes direct from indirect prompt injection? | 600-1 p15 | 600-1 p15, 100-1 p13, 600-1 p11 | 1 |
| 36 | How can poisoning affect the integrity of training data? | 600-1 p15 | 100-1 p43, 600-1 p15, 600-1 p11 | 2 |
| 37 | How could memorised output create intellectual property concerns? | 600-1 p15 | 600-1 p31, 100-1 p21, 600-1 p30 | miss |
| 38 | What should organisations consider when retiring a generative AI system? | 600-1 p21 | 600-1 p6, 600-1 p5, 100-1 p43 | miss |
| 39 | How should an organisation assess supplier risk for generative AI? | 600-1 p25 | 100-1 p4, 600-1 p5, 600-1 p6 | miss |
| 40 | How should incident response plans account for third-party generative AI technologies? | 600-1 p26 | 600-1 p26, 600-1 p56, 600-1 p26 | 1 |
| 41 | What exercises involving chaos testing can expose system risks? | 600-1 p31 | 100-1 p19, 600-1 p43, 600-1 p36 | miss |
| 42 | How should consent for future data use be considered? | 600-1 p34 | 600-1 p34, 600-1 p31, 600-1 p30 | 1 |
| 43 | Which purpose-built environment is suggested for empirical testing? | 600-1 p35 | 600-1 p53, 100-1 p41, 100-1 p14 | miss |
| 44 | How should the reliability of watermarking be measured? | 600-1 p37 | 600-1 p37, 600-1 p55, 600-1 p37 | 1 |
| 45 | What instructions for annotators and red teams should be documented? | 600-1 p38 | 600-1 p54, 600-1 p54, 600-1 p55 | miss |
| 46 | What limitations of fairness benchmarks should teams record? | 600-1 p40 | 600-1 p40, 600-1 p33, 100-1 p22 | 1 |
| 47 | Why measure the ratio of synthetic to non-synthetic training data? | 600-1 p41 | 100-1 p43, 600-1 p41, 100-1 p36 | 2 |
| 48 | When should a poorly performing pre-trained model be retrained or retired? | 600-1 p48 | 100-1 p43, 600-1 p48, 600-1 p47 | 2 |
| 49 | How can content provenance help trace the origin of media? | 600-1 p55,56 | 600-1 p32, 600-1 p55, 600-1 p55 | 2 |
| 50 | How does incident sharing help trace harmful outcomes? | 600-1 p57 | 600-1 p56, 600-1 p57, 100-1 p4 | 2 |
