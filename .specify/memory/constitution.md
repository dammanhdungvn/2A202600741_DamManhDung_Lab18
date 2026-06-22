<!--
SYNC IMPACT REPORT
==================
- Version change: none -> 1.0.0
- Bump type: MAJOR (Initial Ratification)
- List of modified principles:
  - PRINCIPLE_1: Advanced Chunking Strategy (Initialized)
  - PRINCIPLE_2: Normalized Vietnamese Segmentation (Initialized)
  - PRINCIPLE_3: Hybrid Retrieval & RRF Fusion (Initialized)
  - PRINCIPLE_4: Cross-Encoder Reranking (Initialized)
  - PRINCIPLE_5: Cost-Optimized Single-Call Enrichment (Initialized)
- Added sections:
  - Quality Gates & Performance Standards (SECTION_2)
  - Testing & Compliance Review (SECTION_3)
- Removed sections: None
- Templates requiring updates:
  - .specify/templates/plan-template.md (✅ updated - rules verified and aligned)
  - .specify/templates/spec-template.md (✅ updated - requirements verified and aligned)
  - .specify/templates/tasks-template.md (✅ updated - task structures aligned)
- Follow-up TODOs: None
-->
# Lab 18 Production RAG Constitution

## Core Principles

### I. Advanced Chunking Strategy
All text corpus processing MUST utilize advanced chunking strategies—specifically Semantic (using `all-MiniLM-L6-v2` similarity split at a 0.85 threshold), Hierarchical (parent size 2048, child size 256 with child-to-parent ID links), or Structure-Aware (split by Markdown headers and injecting header titles into section metadata)—instead of basic paragraph splitting.
- **Rationale**: Paragraph-level chunks break logical contexts and lead to poor precision or retrieval failure. Hierarchical parent-child sizing retrieves precise child matches while serving richer parent context to the LLM.

### II. Normalized Vietnamese Segmentation
All Vietnamese corpus texts and incoming queries MUST be word-segmented using `underthesea`. Furthermore, all compound word underscores (`_`) MUST be replaced with spaces (` `) before indexing and BM25 search.
- **Rationale**: BM25 relies on space-based tokenization. Keeping underscores (e.g. `nghỉ_phép`) causes search queries for "nghỉ phép" to fail to match.

### III. Hybrid Retrieval & RRF Fusion
The search pipeline MUST retrieve candidates using hybrid search (BM25 sparse search + Dense Qdrant vector search using `BAAI/bge-m3`) and merge these candidate lists using Reciprocal Rank Fusion (RRF) with constant `k = 60`.
- **Rationale**: Dense search provides semantic recall but misses exact keywords (e.g., version numbers, codes). BM25 handles keywords. RRF merges their rankings without score normalization issues.

### IV. Cross-Encoder Reranking
Retrieved documents (top 20) MUST be reranked using the `BAAI/bge-reranker-v2-m3` Cross-Encoder model. The reranked output MUST be sorted in descending order of score and truncated to the top 3 results before generating answers.
- **Rationale**: Cross-Encoder reranking computes query-document relevance more accurately than vector similarity, improving Faithfulness and Context Precision.

### V. Cost-Optimized Single-Call Enrichment
Chunks MUST be enriched with summaries, hypothesis questions, context prepends, and category metadata. To control OpenAI API expenses and execution latency, the enrichment pipeline MUST use a single consolidated prompt (Combined Mode) to perform all extractions in a single LLM call.
- **Rationale**: Consolidating four separate LLM queries into one combined JSON response template reduces token costs by approximately 75%.

## Quality Gates & Performance Standards
- **RAGAS Performance**: The production RAG pipeline MUST score $\ge 0.70$ on at least 3 out of 4 metrics (Faithfulness, Answer Relevancy, Context Precision, Context Recall).
- **Failure Analysis**: For the bottom-N worst performing questions, developers MUST perform a Failure Analysis utilizing a Diagnostic Tree mapping low scores to concrete fixes.

## Testing & Compliance Review
- **Test-Driven Verification**: All changes to chunking, search, reranking, evaluation, and enrichment modules MUST pass the complete suite of tests in `tests/` via `pytest`.
- **Zero TODO Rule**: No `# TODO:` markers are permitted in code files under `src/` prior to final submission.
- **Automated Validation**: Codebases must pass `check_lab.py` checks before being flagged as ready for grading.

## Governance
- This constitution serves as the authority for the Production RAG Pipeline design constraints.
- Any amendment to thresholds or models must be approved by the lead architect and updated in the project plan.
- Constitution version updates follow semantic versioning rules: Major bumps for principle removals/updates, Minor for new constraints/sections, Patch for non-semantic corrections.

**Version**: 1.0.0 | **Ratified**: 2026-06-22 | **Last Amended**: 2026-06-22
