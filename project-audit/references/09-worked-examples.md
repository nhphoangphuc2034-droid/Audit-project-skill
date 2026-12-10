# 09 — Ví dụ minh hoạ và bài học từ một audit thực tế

Nguồn: một báo cáo audit kiến trúc + RCA + lifecycle của một monorepo nghiên cứu-kỹ thuật, và bản audit ngược chính báo cáo đó. Tên dự án và chi tiết nội bộ đã được ẩn. Dùng file này khi cần một ví dụ cụ thể, hoặc khi audit lại một báo cáo audit.

## Mục lục
1. Điều báo cáo gốc làm tốt (nên bắt chước)
2. Điều báo cáo gốc thiếu (skill này sửa)
3. Mẫu vấn đề tái diễn ở nhiều project
4. Cách audit lại một báo cáo audit

---

## 1. Điều báo cáo gốc làm tốt (nên bắt chước)

| Thực hành | Vì sao đáng giữ | Nơi dùng trong skill |
|---|---|---|
| Định nghĩa "system" trước khi đếm; loại registry/cấu hình ra khỏi số đếm | Tránh phình số system bằng các biến thể | `02` §1 |
| Mục "thành phần hỗ trợ/lịch sử, không đếm" | Người đọc biết cái gì đã bị loại và vì sao | `02` §10 |
| Graph riêng cho mỗi lifecycle + đồ thị tổng + bảng interface | Thấy cả dữ liệu lẫn ranh giới | `02` §4–8 |
| Nhận diện ba vòng khép kín và rủi ro "thiếu chuỗi bằng chứng" | Rủi ro kiến trúc cấp project dễ bị bỏ sót | `02` §7 |
| Tách *engineering pass* khỏi *hiệu quả thật* | Test pass không đồng nghĩa đạt mục tiêu | `04`, `03` D8 |
| Khai báo workaround khi chạy test; không gán kết quả cây bẩn cho HEAD | Kết quả có bối cảnh thì mới dùng được | `04` §2–3 |
| Phát hiện hợp đồng API lệch tên (mục registry nghe như chạy cả chuỗi) | Lỗi tích hợp khó thấy | `02` §9, `03` D4 |
| Hiệu chỉnh claim ("tamper-evident", "rộng ≠ mới") | Chống đọc quá mức | `03` D7, D8 |
| Roadmap theo gate phụ thuộc; "đừng thêm tính năng trước khi chốt nguồn sự thật" | Đúng thứ tự thì mới đo được | `06` §4 |

## 2. Điều báo cáo gốc thiếu (skill này sửa)

| Thiếu | Hệ quả | Cách skill xử lý |
|---|---|---|
| Không có evidence ID/`path:dòng`; source map chỉ theo thư mục | Người đọc không kiểm lại từng finding | evidence ledger + Phụ lục B (`01` §6, `07`) |
| Cột "root cause" thường là triệu chứng hoặc nguyên nhân trực tiếp | Khuyến nghị chỉ vá, không đặt được guard | RCA ba tầng + 5 Whys + cụm nguyên nhân (`05`) |
| Verdict "chưa sẵn sàng" không có tiêu chí | Không tái lập được phán quyết | rubric readiness R0–R5 (`06` §3) |
| Priority P1/P2/P3 không định nghĩa; bảng finding và roadmap lệch nhau | Ưu tiên mâu thuẫn | rubric P0–P3 + tách ưu tiên/thứ tự + cờ gating (`06` §1–2) |
| Không có quy tắc đếm lifecycle; cặp số 7=7 | Nghi ngờ khớp ngược | quy tắc đếm + ma trận system×lifecycle (`02` §4–5) |
| Mô tả diagram ("phân biệt bằng màu") không khớp mã Mermaid | Mất niềm tin vào hình | quy tắc Mermaid + tự kiểm (`02` §8, `08` B) |
| Bỏ trống bảo mật/license/hiệu năng/vận hành mà không khai báo | Audit trông đầy đủ hơn thực tế | 13 chiều + phần Giới hạn bắt buộc (`03`, `07` §9) |
| Số test thiếu lệnh/môi trường; skip không phân loại | Không tái lập được | bảng 7 trường + phân tích skip (`04` §3–4) |
| Finding nhập từ audit cũ không đánh dấu gián tiếp | Không rõ đã kiểm lại hay chưa | nhãn "gián tiếp" + ma trận claim–evidence (`04` §5) |
| Khẳng định phủ định không nêu cách tìm | Không biết "không thấy" nghĩa là gì | quy tắc phủ định (`04` §6) |
| RCA không có độ tin cậy, falsifier, tiêu chí chấp nhận, effort | Roadmap yêu cầu những thứ audit không tự làm | schema finding (`05` §1) |

## 3. Mẫu vấn đề tái diễn ở nhiều project

Những mẫu này xuất hiện trong audit gốc nhưng hầu như project nào cũng có. Khi audit, chủ động săn chúng:

1. **Cây bẩn + tài liệu nói "đã chấp nhận"** → không biết bản chấp nhận là gì. (D1)
2. **Manifest rỗng hoặc thiếu, test phụ thuộc đường dẫn tuyệt đối của máy tác giả** → không tái lập từ clean checkout. (D2)
3. **Archive/snapshot lồng trong repo lệch với cây hiện tại** → người nhận chạy nhầm bản. (D1)
4. **Hai runner/registry làm việc gần giống nhau** → không có entry point chuẩn, so sánh sai giao thức. (D3)
5. **Tên mục registry hứa nhiều hơn hành vi** → bất ngờ tích hợp. (D4)
6. **Cơ chế độc lập/kiểm soát chỉ là khả năng, mặc định mềm hoặc fallback âm thầm** → bias tự đánh giá. (D6)
7. **Chuỗi bằng chứng đứt** (không run_id/commit/hash thống nhất) → không trả lời được "thay đổi nào gây ra kết quả nào". (D7)
8. **Metric proxy được đọc như verdict; kết quả từ backend giả được đọc như hiệu quả thật.** (D8)
9. **Tri thức dự án ở nhiều kênh** (file, DB, lịch sử git) mà không rõ nguồn nào chuẩn. (D12)
10. **Quy trình governance mô tả đẹp nhưng người xác nhận không độc lập hoặc không có dấu vết tuân thủ.** (D13)

## 4. Cách audit lại một báo cáo audit

Khi đối tượng là một báo cáo audit (hoặc khi người dùng muốn chưng cất nó):
1. Đọc hết, đánh số dòng; lập bảng *khẳng định đáng kể → dòng*.
2. Chạy danh sách `08-self-check.md` như một bộ kiểm; mỗi mục không đạt thành finding (M-xx) có `file:dòng` làm bằng chứng. Dùng `grep` để kiểm các lỗi cơ học (mô tả diagram vs mã, chiều bị bỏ trống, thiếu `path:dòng`).
3. Với mỗi finding, RCA ba tầng; gom thành cụm (thường: viết dạng tường thuật không schema; thiếu rubric định nghĩa trước; không có bước tự kiểm độc lập).
4. Phân biệt cái đáng chưng cất (thực hành tốt) và cái đặc thù project (loại bỏ).
5. Báo cáo kèm bảng ánh xạ *điểm yếu → nơi skill xử lý*.
