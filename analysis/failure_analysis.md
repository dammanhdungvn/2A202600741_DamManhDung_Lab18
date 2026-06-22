# Failure Analysis — Lab 18: Production RAG

**Nhóm:** Đàm Mạnh Dũng  
**Thành viên:** Đàm Mạnh Dũng · M1/M2/M3/M4/M5

---

## RAGAS Scores

| Metric | Naive Baseline | Production | Δ |
|--------|---------------|------------|---|
| Faithfulness | 0.7708 | 0.8655 | +0.0947 |
| Answer Relevancy | 0.8365 | 0.8931 | +0.0566 |
| Context Precision | 0.9386 | 0.8458 | -0.0928 |
| Context Recall | 0.9250 | 0.8917 | -0.0333 |

## Bottom-5 Failures

### #1
- **Question:** Một nhân viên Senior có 9 năm thâm niên được nghỉ bao nhiêu ngày phép năm và lương trong khoảng nào?
- **Expected:** Theo chính sách v2024: 15 ngày cơ bản + 3 ngày thâm niên (9÷3=3) = 18 ngày phép. Lương Senior (P3-P4): 20-35 triệu VNĐ/tháng.
- **Got:** Một nhân viên Senior có 9 năm thâm niên được nghỉ 18 ngày phép năm, và không tìm thấy thông tin về mức lương trong đoạn văn.
- **Worst metric:** answer_relevancy (0.00)
- **Error Tree:** Output sai (thiếu thông tin lương) → Context thiếu (chỉ retrieve được tài liệu phép năm, thiếu tài liệu bảng lương) → Query OK? (Query đúng nhưng retrieval không tìm thấy do độ tương đồng ngữ nghĩa bị pha loãng).
- **Root cause:** Câu hỏi kết hợp hai chủ đề khác nhau (số ngày phép và mức lương) nằm ở hai tài liệu khác nhau. Hệ thống tìm kiếm không recall đủ cả hai tài liệu.
- **Suggested fix:** Cải thiện hybrid search hoặc cấu hình query expansion/rewriting để tách thành hai câu hỏi con khi thực hiện tìm kiếm.

### #2
- **Question:** Nếu cần mua một chiếc laptop 30 triệu cho nhân viên mới, ai phê duyệt và cần gì từ phòng CNTT?
- **Expected:** Laptop 30 triệu nằm trong khoảng 5-50 triệu nên cần Giám đốc phòng ban (Director) phê duyệt. Ngoài ra, mua sắm thiết bị CNTT cần có xác nhận cấu hình kỹ thuật từ phòng CNTT trước khi đề xuất. Cần đính kèm ít nhất 3 báo giá vì trên 10 triệu.
- **Got:** Giám đốc phòng ban sẽ phê duyệt, và cần có xác nhận của phòng CNTT về cấu hình kỹ thuật trước khi đề xuất mua laptop.
- **Worst metric:** context_precision (0.00)
- **Error Tree:** Output đúng → Context thừa nhiều chunk không liên quan → Query OK? (Query OK)
- **Root cause:** Các chunk khác về quy chế mua sắm hoặc báo giá có độ tương đồng cao nên bị retrieve nhầm, làm giảm context precision dù câu trả lời tạo ra vẫn rất chuẩn xác.
- **Suggested fix:** Tăng cường bộ lọc metadata hoặc huấn luyện lại reranker để loại bỏ các chunk có tính chất chung chung.

### #3
- **Question:** Nhân viên tạm ứng 15 triệu, sau 20 ngày mới thanh toán. Bị phạt bao nhiêu?
- **Expected:** Thời hạn thanh toán là 15 ngày. Quá hạn 5 ngày, bị tính phí 2%/tháng trên 15.000.000 VNĐ = 300.000 VNĐ/tháng (tính pro-rata khoảng 50.000 VNĐ cho 5 ngày).
- **Got:** Nhân viên bị phạt 500.000 VNĐ.
- **Worst metric:** faithfulness (0.25)
- **Error Tree:** Output sai phép tính → Context đúng → Query OK? (Query OK)
- **Root cause:** LLM Reasoning/Arithmetic Error. LLM tính toán sai phép chia ngày: viết `(0.02 / 30) * 5 * 15,000,000` nhưng lại tính ra kết quả là 500.000 thay vì 50.000 VNĐ.
- **Suggested fix:** Sử dụng System Prompt hướng dẫn LLM không tự thực hiện phép nhân chia số học hoặc tích hợp Tool-use (python interpreter).

### #4
- **Question:** Nhân viên được tài trợ khóa học 25 triệu, nghỉ việc sau 8 tháng hoàn thành khóa học. Phải hoàn trả bao nhiêu?
- **Expected:** Nhân viên phải cam kết làm việc ít nhất 1 năm sau khi hoàn thành khóa học. Nghỉ sau 8 tháng là trước hạn cam kết, phải hoàn trả 100% chi phí tức 25.000.000 VNĐ.
- **Got:** Nhân viên phải hoàn trả 100% chi phí đào tạo đã được tài trợ vì nghỉ việc trước thời hạn cam kết 1 năm. Khóa học được tài trợ là 25 triệu, nên nhân viên phải hoàn trả: 25.000.000 VNĐ.
- **Worst metric:** faithfulness (0.33)
- **Error Tree:** Output đúng → Context đúng → Query OK? (Query OK)
- **Root cause:** RAGAS đánh giá sai lệch hoặc chấm điểm thấp do cách diễn đạt của LLM và cách bố trí câu chữ khác so với văn bản gốc dù ngữ nghĩa hoàn toàn chính xác.
- **Suggested fix:** Tinh chỉnh prompt để câu trả lời sinh ra bám sát hơn với cấu trúc của context.

### #5
- **Question:** Có cần kích hoạt xác thực đa yếu tố (MFA) không?
- **Expected:** Có, theo chính sách mật khẩu v2.0 hiện hành, tất cả nhân viên bắt buộc kích hoạt MFA cho email, VPN và hệ thống nội bộ. Chính sách cũ v1.0 không yêu cầu MFA.
- **Got:** Có, tất cả nhân viên bắt buộc phải kích hoạt xác thực đa yếu tố (MFA) cho tài khoản email, VPN và các hệ thống nội bộ.
- **Worst metric:** context_recall (0.50)
- **Error Tree:** Output đúng một phần → Context thiếu chi tiết về chính sách cũ v1.0 → Query OK? (Query OK)
- **Root cause:** Tài liệu chính sách cũ v1.0 không được retrieve đầy đủ nên LLM không thể đề cập tới việc chính sách cũ không yêu cầu MFA.
- **Suggested fix:** Cải thiện phân đoạn chunking để gom nhóm các phiên bản chính sách khác nhau lại gần nhau.

---

## Case Study (cho presentation)

**Question chọn phân tích:** "Nhân viên tạm ứng 15 triệu, sau 20 ngày mới thanh toán. Bị phạt bao nhiêu?"

**Error Tree walkthrough:**
1. Output đúng? → Sai số học (LLM tính ra 500.000 VNĐ thay vì 50.000 VNĐ do tính sai số thập phân).
2. Context đúng? → Đúng (tài liệu về quy chế tạm ứng và mức phạt 2%/tháng đã được retrieve đầy đủ).
3. Query rewrite OK? → OK.
4. Fix ở bước: LLM reasoning/generation. Cần bổ sung chỉ dẫn rõ ràng trong System Prompt để LLM trả lời công thức thay vì tự tính toán số học, hoặc sử dụng Tool-use.

**Nếu có thêm 1 giờ, sẽ optimize:**
- Tích hợp Python REPL tool (Agentic RAG) để thực hiện tính toán số học chính xác tuyệt đối cho các câu hỏi liên quan đến con số, ngày tháng, và tiền bạc.
