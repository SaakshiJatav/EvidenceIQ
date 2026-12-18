## Evaluation Results

| Metric | Result |
|---|---:|
| Source documents | 2 |
| PDF pages | 112 |
| Indexed chunks | 223 |
| Embedding dimensions | 384 |
| Initial evaluation cases passed | 10/10 |
| Automated unit tests passed | 41/41 |
| Extended retrieval benchmark | 50 questions |
| Hit@1 | 54% |
| Hit@3 | 76% |
| MRR@3 | 0.643 |

The extended benchmark evaluates page-level
semantic retrieval across both NIST documents.

The expected source page appeared among the
top three retrieved chunks for 38 of 50 questions.

These results measure internal retrieval performance.
They do not establish overall answer accuracy or
performance on unseen documents.

[View extended evaluation report](evaluation_50.md)
