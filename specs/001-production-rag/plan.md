# Implementation Plan: Production RAG Pipeline

**Branch**: `001-production-rag` | **Date**: 2026-06-22 | **Spec**: [spec.md](file:///home/dammanhdungvn/workspace/ai-in-action/day18/Day18-Track3-Production-RAG-batch-2-main/specs/001-production-rag/spec.md)

**Input**: Feature specification from [spec.md](file:///home/dammanhdungvn/workspace/ai-in-action/day18/Day18-Track3-Production-RAG-batch-2-main/specs/001-production-rag/spec.md)

## Summary

The primary objective is to implement a robust, high-performance, and cost-effective RAG pipeline for Vietnamese corporate policy documents. The technical approach involves:
- Phased advanced chunking (Semantic similarity, Hierarchical parent/child, and Structure-aware headers).
- Local dense embedding matching in Qdrant combined with Vietnamese-normalized BM25 search.
- Rank merging using Reciprocal Rank Fusion (RRF) at $k=60$.
- High-precision re-ranking with the `BAAI/bge-reranker-v2-m3` Cross-Encoder.
- Single-call combined LLM chunk enrichment to minimize latency and OpenAI token usage.

## Technical Context

**Language/Version**: Python 3.11

**Primary Dependencies**: `pypdf>=4.0`, `underthesea>=6.8`, `rank-bm25>=0.2.2`, `qdrant-client>=1.9`, `sentence-transformers>=3.0`, `flashrank>=0.2`, `ragas>=0.1.10,<0.2`, `datasets>=2.19`, `openai>=1.30`

**Storage**: Qdrant vector database (running locally on port 6333)

**Testing**: pytest

**Target Platform**: Linux server

**Project Type**: library/cli

**Performance Goals**: Reranker average execution time benchmarked; overall query answering within OpenAI latency limits.

**Constraints**: Local execution must pass all unit tests; RAGAS evaluation scores $\ge 0.70$ on at least 3 metrics.

**Scale/Scope**: 28 corporate policy documents (including markdown & scan PDFs); 20 evaluation queries testing multi-hop logic.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- **Gate 1: Advanced Chunking**: Confirmed. Hierarchical parent chunk size (2048) and child size (256) are aligned with Principle I.
- **Gate 2: Normalized Vietnamese Segmentation**: Confirmed. Underthesea tokens with underscores replaced by spaces will be used, aligned with Principle II.
- **Gate 3: Hybrid Search & RRF Fusion**: Confirmed. BM25 and Qdrant dense candidate lists are merged using RRF with $k=60$, aligned with Principle III.
- **Gate 4: Cross-Encoder Reranking**: Confirmed. Reranker utilizes `BAAI/bge-reranker-v2-m3` returning top 3, aligned with Principle IV.
- **Gate 5: Single-Call Enrichment**: Confirmed. Consolidated single call combined enrichment is supported, aligned with Principle V.

## Project Structure

### Documentation (this feature)

```text
specs/001-production-rag/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
└── checklists/
    └── requirements.md  # Spec checklist
```

### Source Code (repository root)

```text
src/
├── m1_chunking.py       # Module 1: Advanced Chunking
├── m2_search.py         # Module 2: Hybrid Search
├── m3_rerank.py         # Module 3: Reranking
├── m4_eval.py           # Module 4: Evaluation & Failure analysis
├── m5_enrichment.py     # Module 5: Chunk Enrichment
└── pipeline.py          # Orchestration pipeline

tests/                   # Unit tests
├── test_m1.py
├── test_m2.py
├── test_m3.py
├── test_m4.py
└── test_m5.py
```

**Structure Decision**: Option 1: Single project structure, with `src/` holding the modules and `tests/` holding the corresponding pytest test suites.

## Complexity Tracking

No violations of the project constitution are identified. All architectural decisions fully adhere to core principles.
