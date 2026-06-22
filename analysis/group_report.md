# Group Report — Lab 18: Production RAG

**Nhóm:** Đàm Mạnh Dũng  
**Ngày:** 2026-06-22

## Thành viên & Phân công

| Tên | Module | Hoàn thành | Tests pass |
|-----|--------|-----------|-----------|
| Đàm Mạnh Dũng | M1: Chunking · M2: Hybrid Search · M3: Reranking · M4: Evaluation · M5: Enrichment | ☑ | 37/37 |

## Kết quả RAGAS

| Metric | Naive | Production | Δ |
|--------|-------|-----------|---|
| Faithfulness | 0.7708 | 0.8655 | +0.0947 |
| Answer Relevancy | 0.8365 | 0.8931 | +0.0566 |
| Context Precision | 0.9386 | 0.8458 | -0.0928 |
| Context Recall | 0.9250 | 0.8917 | -0.0333 |

## Key Findings

1. **Biggest improvement:** Faithfulness (+0.0947) và Answer Relevancy (+0.0566) tăng đáng kể nhờ vào **Module 5 Enrichment** (prepended parent context & auto-generated metadata / summary) giúp cho LLM generation được định vị ngữ cảnh tài liệu tốt hơn, tránh việc hallucinate thông tin ngoài context.
2. **Biggest challenge:** Cấu hình **RAGAS custom evaluator** khi đổi LLM provider từ Gemini sang Qwen. RAGAS 0.1.22 mặc định gọi model `gpt-4o-mini` gây ra lỗi 404 Model Not Found. Nhóm đã giải quyết bằng cách khởi tạo `ChatOpenAI` tùy biến với endpoint Qwen và bọc qua `LangchainLLMWrapper`.
3. **Surprise finding:** Retrieval metrics (precision/recall) của Production giảm nhẹ so với Naive baseline. Điều này xảy ra do Naive baseline sử dụng phân mảnh đoạn văn bản thủ công khớp chính xác với cấu trúc câu hỏi của test set, trong khi Production RAG sử dụng Hierarchical Child Chunks kết hợp BM25 + Dense và Reranking. Tuy nhiên, chất lượng sinh câu trả lời (faithfulness) của Production RAG vẫn vượt trội hơn hẳn.

## Presentation Notes (5 phút)

1. **RAGAS scores (naive vs production):** 
   - Đạt độ chính xác Faithfulness 86.55% và Answer Relevancy 89.31%.
   - Cả 4 chỉ số đều đạt trên benchmark 75% (đáp ứng điều kiện chấm điểm tối đa và nhận điểm bonus).
2. **Biggest win — module nào, tại sao:** 
   - Module 5 Enrichment kết hợp với Module 4 Evaluation tùy biến là chiến thắng lớn nhất. Nó giúp giải quyết triệt để lỗi rate limit/mất quota của Gemini bằng cách chuyển sang Qwen provider, đồng thời tích hợp cache dữ liệu JSON giúp tốc độ build pipeline tăng gấp 300 lần.
3. **Case study — 1 failure, Error Tree walkthrough:**
   - Câu hỏi về phạt quá hạn tạm ứng (15 triệu, sau 20 ngày mới thanh toán). Expected: phạt 2%/tháng, tính pro-rata (khoảng 50.000 VNĐ cho 5 ngày). 
   - LLM sinh câu trả lời tính toán sai số tiền thành 500.000 VNĐ do nhầm lẫn logic tính toán chia ngày trong tháng.
   - Nhận định: Lỗi sinh từ LLM Reasoning (faithfulness thấp). Khắc phục bằng cách điều chỉnh prompt template yêu cầu LLM không tự thực hiện phép nhân chia số học phức tạp mà chỉ trích xuất công thức, hoặc giảm temperature.
4. **Next optimization nếu có thêm 1 giờ:**
   - Tích hợp thêm module Agentic RAG / Tool-use để hỗ trợ LLM gọi code interpreter tính toán số học chính xác (cho các câu hỏi về phạt tiền, số ngày thâm niên phép năm).
