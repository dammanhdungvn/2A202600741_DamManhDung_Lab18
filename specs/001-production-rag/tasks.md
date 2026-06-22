# Tasks: Production RAG Pipeline

**Input**: Design documents from [specs/001-production-rag/](file:///home/dammanhdungvn/workspace/ai-in-action/day18/Day18-Track3-Production-RAG-batch-2-main/specs/001-production-rag/)

**Prerequisites**: [plan.md](file:///home/dammanhdungvn/workspace/ai-in-action/day18/Day18-Track3-Production-RAG-batch-2-main/specs/001-production-rag/plan.md), [spec.md](file:///home/dammanhdungvn/workspace/ai-in-action/day18/Day18-Track3-Production-RAG-batch-2-main/specs/001-production-rag/spec.md), [research.md](file:///home/dammanhdungvn/workspace/ai-in-action/day18/Day18-Track3-Production-RAG-batch-2-main/specs/001-production-rag/research.md), [data-model.md](file:///home/dammanhdungvn/workspace/ai-in-action/day18/Day18-Track3-Production-RAG-batch-2-main/specs/001-production-rag/data-model.md)

**Tests**: Unit tests are located in the `tests/` directory and will verify correct implementation.

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Initial local environment and dependencies setup

- [x] T001 Setup virtual environment packages via `uv pip install pytest`
- [x] T002 Start the local Qdrant container using `docker compose up -d` in `docker-compose.yml`
- [x] T003 Pre-download model checkpoints (`all-MiniLM-L6-v2`, `BAAI/bge-m3`, `BAAI/bge-reranker-v2-m3`) to avoid runtime timeouts

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Global system configurations

- [x] T004 Copy `.env.example` to `.env` and configure `OPENAI_API_KEY` for API interactions

---

## Phase 3: User Story 1 - Advanced Chunking and Enrichment (Priority: P1)

**Goal**: Split raw policy texts into coherent logical chunks and enrich them with context metadata

**Independent Test**: Run `pytest tests/test_m1.py` and `pytest tests/test_m5.py`

- [x] T005 [P] [US1] Implement semantic chunking `chunk_semantic` using `SentenceTransformer` with similarity split threshold of 0.85 in `src/m1_chunking.py`
- [x] T006 [P] [US1] Implement hierarchical parent-child chunking `chunk_hierarchical` with parent size 2048 and child size 256 in `src/m1_chunking.py`
- [x] T007 [P] [US1] Implement structure-aware header-based chunking `chunk_structure_aware` in `src/m1_chunking.py`
- [x] T008 [P] [US1] Implement individual chunk enrichment methods (`summarize_chunk`, `generate_hypothesis_questions`, `contextual_prepend`, `extract_metadata`) with local extractive fallbacks in `src/m5_enrichment.py`
- [x] T009 [P] [US1] Implement combined single-call enrichment `_enrich_single_call` returning JSON format to optimize API costs in `src/m5_enrichment.py`
- [x] T010 [US1] Run unit tests `pytest tests/test_m1.py` and `pytest tests/test_m5.py` to verify advanced chunking and enrichment pass completely

---

## Phase 4: User Story 2 - Hybrid Retrieval and Fusion (Priority: P2)

**Goal**: Retrieve chunks matching terms and semantics, and merge them with Reciprocal Rank Fusion

**Independent Test**: Run `pytest tests/test_m2.py`

- [x] T011 [P] [US2] Implement Vietnamese segmentation `segment_vietnamese` using `underthesea` replacing compound word underscores with spaces in `src/m2_search.py`
- [x] T012 [P] [US2] Implement sparse indexing and search `BM25Search` using `BM25Okapi` in `src/m2_search.py`
- [x] T013 [P] [US2] Implement dense indexing and search `DenseSearch` using Qdrant client `query_points` and `BAAI/bge-m3` vectors in `src/m2_search.py`
- [x] T014 [US2] Implement rank merging `reciprocal_rank_fusion` with constant $k=60$ in `src/m2_search.py`
- [x] T015 [US2] Run unit tests `pytest tests/test_m2.py` to confirm correct keyword and semantic retrieval

---

## Phase 5: User Story 3 - Cross-Encoder Reranking (Priority: P3)

**Goal**: Apply Cross-Encoder relevance score checks to candidate documents

**Independent Test**: Run `pytest tests/test_m3.py`

- [x] T016 [US3] Implement Cross-Encoder reranking `CrossEncoderReranker.rerank` loading `BAAI/bge-reranker-v2-m3` and returning sorted top 3 results in `src/m3_rerank.py`
- [x] T017 [US3] Run unit tests `pytest tests/test_m3.py` to verify reranker sorts by relevance and reports performance stats

---

## Phase 6: User Story 4 - RAGAS Evaluation & Failure Diagnosis (Priority: P4)

**Goal**: Run metrics evaluations and diagnostic mapping

**Independent Test**: Run `pytest tests/test_m4.py`

- [x] T018 [P] [US4] Implement dataset evaluation wrapper `evaluate_ragas` using faithfulness, answer relevancy, context precision, and context recall in `src/m4_eval.py`
- [x] T019 [P] [US4] Implement diagnostic mapping `failure_analysis` utilizing average score ranks and a Diagnostic Tree in `src/m4_eval.py`
- [x] T020 [US4] Run unit tests `pytest tests/test_m4.py` to confirm RAGAS and error diagnosis operate correctly

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Run pipeline execution and finalize deliverables

- [ ] T021 Execute pipeline orchestration scripts by running `main.py` to output naive baseline and production RAG metrics
- [ ] T022 Populate failure details in `analysis/failure_analysis.md` and metrics in `analysis/group_report.md`
- [ ] T023 Write individual learning reflection markdown report under `analysis/reflections/`
- [ ] T024 Perform final format checks by executing `check_lab.py` to confirm zero TODO count and success status

---

## Dependencies & Execution Order

### Phase Dependencies
```mermaid
graph TD
    Phase1[Phase 1: Setup] --> Phase2[Phase 2: Foundational]
    Phase2 --> Phase3[Phase 3: US1 Chunk & Enrich]
    Phase3 --> Phase4[Phase 4: US2 Hybrid Search]
    Phase4 --> Phase5[Phase 5: US3 Reranking]
    Phase5 --> Phase6[Phase 6: US4 RAGAS Eval]
    Phase6 --> Phase7[Phase 7: Polish]
```

---

## Parallel Execution Examples

### Parallel Tasks in Phase 3 (US1)
```bash
# Developers can work on different chunking strategies and enrichments in parallel
DeveloperA: "Implement semantic chunking in src/m1_chunking.py"
DeveloperB: "Implement structure-aware chunking in src/m1_chunking.py"
DeveloperC: "Implement single-call enrichment in src/m5_enrichment.py"
```

### Parallel Tasks in Phase 4 (US2)
```bash
# Sparse (BM25) and Dense indexing tasks are isolated
DeveloperA: "Implement BM25 indexing in src/m2_search.py"
DeveloperB: "Implement Qdrant Dense indexing in src/m2_search.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)
1. Complete setup and foundational steps (T001 - T004).
2. Complete chunking implementation and run tests (T005 - T010).
3. Validate that chunks are formatted correctly before starting the indexers.
