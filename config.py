"""Shared configuration for Lab 18."""

import os
from dotenv import load_dotenv

load_dotenv()

# --- API Keys & Providers ---
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
BASE_URL = os.getenv("BASE_URL", "https://ai-gateway.antco.ai/")
MODEL_NAME = os.getenv("MODEL_NAME", "gemini/gemini-3.1-flash-lite")

QWEN_API_KEY = os.getenv("QWEN_API_KEY", "")
QWEN_BASE_URL = os.getenv("QWEN_BASE_URL", "")
QWEN_MODEL_NAME = os.getenv("QWEN_MODEL_NAME", "")

# Prioritize Qwen if configured
if QWEN_API_KEY:
    OPENAI_API_KEY = QWEN_API_KEY
    ACTIVE_BASE_URL = QWEN_BASE_URL
    ACTIVE_MODEL_NAME = QWEN_MODEL_NAME
else:
    OPENAI_API_KEY = GEMINI_API_KEY
    ACTIVE_BASE_URL = BASE_URL
    ACTIVE_MODEL_NAME = MODEL_NAME

# --- Qdrant ---
QDRANT_HOST = "localhost"
QDRANT_PORT = 6333
COLLECTION_NAME = "lab18_production"
NAIVE_COLLECTION = "lab18_naive"

# --- Embedding ---
EMBEDDING_MODEL = "BAAI/bge-m3"
EMBEDDING_DIM = 1024

# --- Chunking ---
HIERARCHICAL_PARENT_SIZE = 2048
HIERARCHICAL_CHILD_SIZE = 256
SEMANTIC_THRESHOLD = 0.85

# --- Search ---
BM25_TOP_K = 20
DENSE_TOP_K = 20
HYBRID_TOP_K = 20
RERANK_TOP_K = 3

# --- Paths ---
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
TEST_SET_PATH = os.path.join(os.path.dirname(__file__), "test_set.json")
