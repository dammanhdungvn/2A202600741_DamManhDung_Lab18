# Quickstart & Validation Guide

**Feature**: Production RAG Pipeline | **Date**: 2026-06-22

This guide outlines the commands to setup, run, and validate the baseline and production RAG pipelines.

---

## 1. Prerequisites

1. **Docker Container**: Qdrant database must be active.
   ```bash
   docker compose up -d
   ```
2. **Environment File**: Copy `.env.example` to `.env` and fill in `OPENAI_API_KEY`.
   ```bash
   cp .env.example .env
   ```
3. **Download Models**:
   Pre-download the embedding and cross-encoder models:
   ```bash
   python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"
   python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('BAAI/bge-m3')"
   python -c "from sentence_transformers import CrossEncoder; CrossEncoder('BAAI/bge-reranker-v2-m3')"
   ```

---

## 2. Validation Steps

### Step 1: Run the Naive RAG Baseline
Execute the baseline script to capture the starting scores before advanced optimizations.
```bash
.venv/bin/python naive_baseline.py
```
*Expected Outcome*: Generates `naive_baseline_report.json` with baseline metrics.

### Step 2: Run Unit Tests
Run the unit test suite to verify the logic of the newly implemented modules.
```bash
.venv/bin/pytest tests/ -v
```
*Expected Outcome*: All 37 tests pass successfully with exit code 0.

### Step 3: Run the Production RAG Pipeline
Run the main entry point to execute baseline, production, and compare them.
```bash
.venv/bin/python main.py
```
*Expected Outcome*: Generates `ragas_report.json` inside the `reports/` folder, displaying a comparison table of RAGAS metrics.

### Step 4: Submission Integrity Check
Verify code quality, zero-TODO count, and file formats:
```bash
.venv/bin/python check_lab.py
```
*Expected Outcome*: Script outputs "Bài lab sẵn sàng để nộp!" with exit status code 0.
