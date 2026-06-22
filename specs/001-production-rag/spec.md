# Feature Specification: Production RAG Pipeline

**Feature Branch**: `001-production-rag`

**Created**: 2026-06-22

**Status**: Draft

**Input**: User description: "Implement the production RAG pipeline for Lab18 including M1 Advanced Chunking, M5 Enrichment, M2 Hybrid Search, M3 Rerank, and M4 RAGAS Eval."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Advanced Chunking and Enrichment (Priority: P1)

As a developer, I want to segment and enrich raw documents into semantic, hierarchical, or structure-aware chunks, then enrich them with summaries, hypothesis questions, context prepends, and category metadata so that indexing noise is reduced and search performance is optimized.

**Why this priority**: Correct chunking and enrichment form the foundational data quality layer. If chunks are low quality, subsequent retrieval and generation steps fail.

**Independent Test**: Can be fully verified by executing `pytest tests/test_m1.py` and `pytest tests/test_m5.py`. The chunking must produce non-empty lists of chunks matching character-size constraints, and enrichment must add summaries, hypothesis questions, context prepends, and category metadata payload.

**Acceptance Scenarios**:

1. **Given** raw Vietnamese markdown/PDF documents, **When** I run semantic chunking with a similarity threshold, **Then** I receive a list of chunks grouped by topic coherence.
2. **Given** raw documents, **When** I run hierarchical chunking, **Then** I obtain parent chunks ($\le 2048$ characters) and child chunks ($\le 256$ characters), with each child containing a valid `parent_id` matching its parent's ID.
3. **Given** raw markdown documents, **When** structure-aware chunking runs, **Then** it splits text by header sections and includes header titles in section metadata.
4. **Given** chunks, **When** I enrich them via the combined API call, **Then** a single LLM request extracts summary, hypothesis questions, contextual prepend, and auto metadata in one structured JSON output.

---

### User Story 2 - Hybrid Retrieval and Fusion (Priority: P2)

As a user, I want to query the RAG system using natural language, combining both sparse term matching (BM25) and dense semantic embedding search (Qdrant + `bge-m3`), fused using Reciprocal Rank Fusion (RRF), so that I get highly relevant documents back.

**Why this priority**: Combining sparse and dense search solves keyword mismatches (such as version numbers, policy codes) while retaining semantic similarity, maximizing context recall.

**Independent Test**: Can be verified by running `pytest tests/test_m2.py`. BM25 must index segmented tokens and search successfully, Qdrant must connect, recreate collection, index embeddings, and return cosine distance scores, and RRF must merge candidate lists.

**Acceptance Scenarios**:

1. **Given** raw text, **When** word segmentation executes, **Then** compound words have underscores replaced with spaces for proper tokenization.
2. **Given** user queries, **When** hybrid search is performed, **Then** candidates from BM25 and Dense vector search are merged using the RRF formula: $RRF\_Score(d) = \sum_{m \in M} \frac{1}{60 + rank_m(d) + 1}$.

---

### User Story 3 - Cross-Encoder Reranking (Priority: P3)

As a user, I want retrieved chunks to be reranked using a Cross-Encoder model (`BAAI/bge-reranker-v2-m3`), sorting by exact query-chunk relevance, so that the context provided to the LLM is highly precise and limited to the top 3.

**Why this priority**: Rerankers compute deep query-document relevance, filtering out irrelevant chunks and improving context precision and faithfulness.

**Independent Test**: Verified by running `pytest tests/test_m3.py`. The reranked output must sort documents in descending order of score and return $\le 3$ results.

**Acceptance Scenarios**:

1. **Given** a set of retrieved documents, **When** reranking is applied, **Then** they are sorted by Cross-Encoder score descending.
2. **Given** the query "nghỉ phép" and documents relating to vacation and VPN, **When** reranked, **Then** the vacation-related document must rank higher than the VPN document.

---

### User Story 4 - RAGAS Evaluation & Failure Diagnosis (Priority: P4)

As an analyst, I want to evaluate the generated answers against ground truths using RAGAS metrics and run failure analysis to categorize retrieval or generation issues.

**Why this priority**: Provides quantitative validation of the entire RAG pipeline to ensure accuracy and compliance.

**Independent Test**: Verified by running `pytest tests/test_m4.py`. The evaluation must return faithfulness, answer_relevancy, context_precision, and context_recall scores, and failure analysis must output a list of diagnosed errors.

**Acceptance Scenarios**:

1. **Given** evaluation dataset, **When** RAGAS runs, **Then** it produces faithfulness, answer_relevancy, context_precision, and context_recall metrics.
2. **Given** evaluation results, **When** failure analysis runs, **Then** it calculates the average of all 4 metrics, identifies bottom-N worst questions, and assigns a diagnosis and suggested fix using a Diagnostic Tree.

---

### Edge Cases

- **No API Key**: When `OPENAI_API_KEY` is missing or invalid, M5 enrichment MUST fall back gracefully to extractive heuristics (e.g. first two sentences for summary, sentence fragments for questions, simple title prefixes for prepend) without crashing.
- **No Search Results**: If hybrid search or reranking returns 0 documents, the LLM answering module MUST output "Không tìm thấy thông tin." instead of hallucinating.
- **Special Characters in Qdrant**: Chunks containing complex punctuation or empty texts must be handled gracefully during indexing and embedding.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST support Semantic Chunking using sentence similarity computed via `all-MiniLM-L6-v2`.
- **FR-002**: System MUST support Hierarchical Chunking (parent 2048, child 256) and maintain parent-child links.
- **FR-003**: System MUST support Structure-Aware Chunking splitting text by header sections.
- **FR-004**: System MUST segment Vietnamese text and replace compound word underscores with spaces.
- **FR-005**: System MUST index and search BM25 tokenized documents and Dense embeddings in Qdrant (using `BAAI/bge-m3`).
- **FR-006**: System MUST fuse BM25 and Dense search lists using reciprocal rank fusion with constant $k=60$.
- **FR-007**: System MUST rerank retrieved documents using `BAAI/bge-reranker-v2-m3` Cross-Encoder, sorting by relevance.
- **FR-008**: System MUST support chunk enrichment via summaries, questions, context prepends, and auto-metadata extraction, with fallback strategies.
- **FR-009**: System MUST run RAGAS evaluations (faithfulness, answer relevancy, context precision, context recall) and format reports.
- **FR-010**: System MUST run diagnostic failure analysis matching RAGAS scores to error trees.

### Key Entities

- **Chunk**: Represents a text fragment, its metadata dictionary, and an optional parent_id link.
- **SearchResult**: Represents a retrieved text chunk, its similarity score, metadata, and the method of retrieval (e.g. "bm25", "dense", "hybrid").
- **RerankResult**: Represents a reranked document containing text, original score, reranked score, metadata, and the new rank.
- **EvalResult**: Represents an evaluated Q&A instance containing question, answer, context list, ground truth, and the 4 RAGAS metrics.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: At least 3 out of 4 RAGAS metrics (Faithfulness, Answer Relevancy, Context Precision, Context Recall) MUST score $\ge 0.70$ on the test set.
- **SC-002**: The entire production pipeline (M1 through M5) MUST execute end-to-end with an exit status code of 0.
- **SC-003**: All unit and integration tests in `tests/` MUST pass successfully ($100\%$ test completion).
- **SC-004**: Latency breakdown report must be generated, measuring average reranker latency.

## Assumptions

- **A-001**: The Qdrant service is running locally on port 6333 (via `docker compose`).
- **A-002**: The user has configured a valid `OPENAI_API_KEY` in `.env` for RAGAS evaluation and enrichment LLM requests.
- **A-003**: Python 3.11 environment is used for compatibility with async RAGAS features.
