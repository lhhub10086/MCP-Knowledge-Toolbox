# Retrieval Evaluation Report

QA file: `data/eval/demo_qa.jsonl`

| Strategy | Hit@3 | Hit@5 | MRR | Avg Latency (ms) |
| --- | ---: | ---: | ---: | ---: |
| bm25 | 0.400 | 0.400 | 0.400 | 193.55 |
| vector | 0.340 | 0.340 | 0.340 | 82.97 |
| hybrid | 0.460 | 0.460 | 0.460 | 84.71 |
| hybrid_rerank | 0.460 | 0.460 | 0.460 | 80.97 |

## Analysis

Best observed strategy by Hit@5/MRR: `hybrid`.
Hybrid + rerank MRR delta vs hybrid: `0.000`.
No obvious rerank gain was observed. The demo corpus is synthetic and repetitive by topic, so first-stage retrieval already ranks many expected documents at the top.
These metrics are measured on the local demo corpus and should not be reported as production retrieval quality.
