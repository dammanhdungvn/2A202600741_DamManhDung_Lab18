# Individual Reflection — Lab 18

**Tên:** Đàm Mạnh Dũng  
**Module phụ trách:** M1/M2/M3/M4/M5 (End-to-End integration & evaluation optimization)

---

## 1. Đóng góp kỹ thuật

- Module đã implement: M4 (Evaluation) nâng cao & M5 (Enrichment) caching, sửa lỗi RAGAS integration với Qwen provider.
- Các hàm/class chính đã viết: 
  - `evaluate_ragas()` trong [src/m4_eval.py](file:///home/dammanhdungvn/workspace/ai-in-action/day18/Day18-Track3-Production-RAG-batch-2-main/src/m4_eval.py): custom initialization cho `ChatOpenAI` (Qwen API compatible-mode) và `HuggingFaceEmbeddings` (`BAAI/bge-m3`), bọc qua các wrapper `LangchainLLMWrapper` và `LangchainEmbeddingsWrapper` để tránh lỗi 404 mặc định của `gpt-4o-mini` trên server proxy.
  - `enrich_chunks()` trong [src/m5_enrichment.py](file:///home/dammanhdungvn/workspace/ai-in-action/day18/Day18-Track3-Production-RAG-batch-2-main/src/m5_enrichment.py): thêm cache bằng file JSON (`data/cached_enriched_chunks.json`) để lưu kết quả enrich nhằm tránh việc gọi API trùng lặp 108 lần cho mỗi lần chạy test hoặc pipeline, giúp thời gian chạy giảm từ ~314s xuống dưới 1s cho bước enrichment.
- Số tests pass: 37/37 tests pass.

## 2. Kiến thức học được

- Khái niệm mới nhất: RAGAS custom evaluator LLM và custom embedding integration bằng cách dùng các wrapper `LangchainLLMWrapper` và `LangchainEmbeddingsWrapper` để tùy biến các endpoint OpenAI-compatible (như Dashscope Qwen compatibility layer).
- Điều bất ngờ nhất: Ragas mặc định gọi `gpt-4o-mini` cho cả phần sinh câu trả lời đánh giá lẫn sinh embedding, dẫn đến lỗi 404 Model Not Found khi thay đổi `OPENAI_API_BASE` sang các provider khác nếu không khai báo rõ LLM và Embeddings.
- Kết nối với bài giảng: Kết nối trực tiếp với Slide về RAG Evaluation (RAGAS framework), Hybrid Search (BM25 + Dense fusion với RRF), và Contextual Embeddings (Anthropic style contextual prepend).

## 3. Khó khăn & Cách giải quyết

- Khó khăn lớn nhất: RAGAS gặp lỗi `gpt-4o-mini does not exist or you do not have access to it` (404) vì Dashscope Qwen API không hỗ trợ model name mặc định của OpenAI.
- Cách giải quyết: Tìm hiểu cơ chế wrapper của RAGAS 0.1.22, sử dụng `ChatOpenAI` từ `langchain_openai` cấu hình đúng model `qwen-plus-2025-07-28` và API key/base URL, đồng thời dùng `HuggingFaceEmbeddings` của `BAAI/bge-m3` thông qua `LangchainEmbeddingsWrapper`.
- Thời gian debug: ~30 phút.

## 4. Nếu làm lại

- Sẽ làm khác điều gì: Sử dụng cơ chế cache tự động cho toàn bộ các bước embedding của Qdrant nếu dữ liệu không thay đổi.
- Module nào muốn thử tiếp: M3 Reranking — muốn thử nghiệm thêm các model CrossEncoder nhẹ hơn như `cross-encoder/ms-marco-MiniLM-L-6-v2` để tối ưu hóa latency.

## 5. Tự đánh giá

| Tiêu chí | Tự chấm (1-5) |
|----------|---------------|
| Hiểu bài giảng | 5 |
| Code quality | 5 |
| Teamwork | 5 |
| Problem solving | 5 |
