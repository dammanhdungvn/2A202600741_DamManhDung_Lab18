# Research Report: Production RAG Decisions

**Feature**: Production RAG Pipeline | **Date**: 2026-06-22

This document details the background research and rationales for the model selections and algorithmic settings chosen for the Lab18 Production RAG Pipeline.

---

## 1. Chunking Strategies

### 1.1 Semantic Chunking
- **Decision**: Sentences are grouped based on Cosine Similarity using the `all-MiniLM-L6-v2` encoder model. Similarity splits are triggered when similarity drops below `0.85`.
- **Rationale**: `all-MiniLM-L6-v2` is a lightweight model ($80\text{MB}$) that executes rapidly locally. A threshold of `0.85` represents a balanced trade-off between grouping coherent themes and splitting off distinct topics.
- **Alternatives**: Using `BAAI/bge-m3` for similarity calculation was rejected due to slow inference on CPU.

### 1.2 Hierarchical Chunking
- **Decision**: Parent size `2048` characters; child size `256` characters, linking children back to parents via `parent_id` metadata.
- **Rationale**: A child size of `256` characters contains approximately 2-3 sentences, which provides extremely high precision when matching embeddings. Returning the `2048` character parent chunk to the LLM ensures that the generator receives comprehensive surrounding context.

### 1.3 Structure-Aware Chunking
- **Decision**: Parse multiline Markdown headers matching `^#{1,3}\s+` to define logical section boundaries.
- **Rationale**: Corporate policies are structured strictly around sections (e.g. "Nghỉ phép năm", "Nghỉ ốm"). Grouping chunks by header sections prevents information in a section from leaking or getting split.

---

## 2. Search & Retrieval

### 2.1 Vietnamese Word Segmentation
- **Decision**: Use `underthesea.word_tokenize` and replace underscores `_` with spaces.
- **Rationale**: `underthesea` segments Vietnamese compound words by linking them with underscores (e.g., `nghỉ_phép`). Standard BM25 tokenizes query strings by splitting on whitespace. If we do not map underscores to spaces, a search query for "nghỉ phép" will be tokenized into `["nghỉ", "phép"]` and will fail to match `nghỉ_phép`.

### 2.2 Dense Retrieval
- **Decision**: Use `BAAI/bge-m3` embedding model in Qdrant with Cosine distance.
- **Rationale**: BGE-M3 is highly performant in multilingual and Vietnamese text processing. It has a high embedding dimensionality of `1024` which provides robust representation.

### 2.3 Rank Fusion (RRF)
- **Decision**: Use Reciprocal Rank Fusion (RRF) with constant $k=60$.
- **Rationale**: RRF merges search rankings from sparse and dense search safely without requiring score normalization. $k=60$ is the empirical standard constant that balances top-ranked documents and tail-end documents.

---

## 3. Cross-Encoder Reranking

- **Decision**: Use `BAAI/bge-reranker-v2-m3` to calculate relevance scores for top 20 documents, filtering down to top 3.
- **Rationale**: Cross-Encoder models compute joint query-document interactions, leading to significantly higher context precision than bi-encoder cosine similarities.

---

## 4. Chunk Enrichment

- **Decision**: Consolidated single API call to `gpt-4o-mini` extracting summary, questions, context prepends, and category in a single JSON structure.
- **Rationale**: Reduces API cost and execution latency by $75\%$ compared to performing four separate LLM calls.
