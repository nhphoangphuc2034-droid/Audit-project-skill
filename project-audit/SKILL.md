---
name: project-audit
description: Audit toàn diện một project/repo bất kỳ (phần mềm, data/ML, nghiên cứu-thí nghiệm, hạ tầng, tài liệu), phân tích nguyên nhân gốc (RCA) và lập roadmap theo thứ tự phụ thuộc, kèm verdict sẵn sàng (readiness). Hãy dùng skill này bất cứ khi nào người dùng nói "audit", "rà soát", "đánh giá project/repo/kiến trúc", "RCA", "root cause", "tìm nguyên nhân gốc", "project này có ổn không", "sẵn sàng release chưa", "technical due diligence", "đếm system/lifecycle", "vẽ lifecycle graph", "vì sao khó tái lập/lộn xộn", hoặc đưa một thư mục/zip/repo và muốn biết tình trạng tổng thể — kể cả khi họ không nhắc chữ "audit". Cũng dùng để audit lại chính một báo cáo audit có sẵn. Không dùng cho review một PR/diff nhỏ hay debug một lỗi đơn lẻ.
---

# Project Audit & RCA

Skill này biến "nhìn qua thấy ổn/không ổn" thành một báo cáo mà người khác kiểm tra lại được: mỗi kết luận có bằng chứng, mỗi vấn đề có nguyên nhân gốc, và mỗi bước sửa có thứ tự lý do. Nó được chưng cất từ một audit kiến trúc thực tế và từ việc audit ngược lại chính báo cáo audit đó để loại các điểm yếu của nó.

## Nguyên tắc cốt lõi (và lý do)

1. **Bằng chứng trước, kết luận sau.** Báo cáo audit chỉ có giá trị khi người đọc kiểm tra lại được. Mỗi finding trỏ tới evidence ID trong *evidence ledger* (lệnh đã chạy, `path:dòng`, hash). Câu không có evidence thì hạ xuống INFERRED hoặc UNKNOWN, không bỏ đi mà cũng không viết như sự thật.
2. **Bốn mức tri thức.** Gắn nhãn cho mọi khẳng định quan trọng: `VERIFIED` (tự chạy/đọc, có evidence), `OBSERVED` (đọc thấy, chưa chạy), `INFERRED` (suy luận từ tín hiệu), `UNKNOWN` (chưa xem/ngoài phạm vi). Dùng nhãn này để người đọc biết nên tin đến đâu.
3. **Có control ≠ control được cưỡng chế ≠ control có bằng chứng hoạt động.** Một cơ chế tồn tại trong code (tách vai, quality guard, kiểm tra hash...) chưa chắc đang bật mặc định hay đã từng chạy. Luôn hỏi cả ba tầng.
4. **Test pass ≠ sản phẩm đạt mục tiêu.** Test chứng minh harness nhất quán; hiệu quả/chất lượng thật cần bằng chứng khác (dữ liệu thật, đánh giá độc lập). Tách "engineering evidence" khỏi "outcome evidence".
5. **Triệu chứng ≠ nguyên nhân.** "Archive thiếu 4 module" là triệu chứng; "không có quy trình release và manifest" mới là nguyên nhân gốc. RCA phải đi tới tầng có thể đặt *guard* ngăn tái diễn (xem `references/05-rca-method.md`).
6. **Audit là chỉ-đọc.** Không sửa nguồn của đối tượng audit. Workaround môi trường (alias, biến môi trường, file tạm) phải khai báo rõ và gỡ sau khi chạy, rồi chứng minh đã gỡ.
7. **Verdict suy ra từ rubric, không từ cảm giác.** Dùng bảng tiêu chí readiness trong `references/06-severity-and-readiness.md`; báo cáo cho thấy tiêu chí nào đạt/không đạt.
8. **Ưu tiên ≠ thứ tự thực hiện.** Mức nghiêm trọng (P0–P3) nói điều gì quan trọng; thứ tự roadmap suy ra từ đồ thị phụ thuộc. Một mục P2 mà chặn mục P1 phải được đẩy lên cổng trước.

## Quy trình 7 pha

Chọn độ sâu theo yêu cầu: **Quick** (1–2 giờ công: Pha 0, 1, 3 với các chiều trọng yếu, 5 ngắn), **Standard** (mặc định: đủ 7 pha), **Deep** (thêm kiểm chứng chạy thật, đo coupling, đối chiếu từng claim). Nếu không rõ, chọn Standard và nói rõ lựa chọn trong phần phạm vi.

### Pha 0 — Chốt phạm vi và hợp đồng audit
Đọc `references/01-scope-and-inventory.md`. Xác định: đối tượng (đường dẫn/commit/artifact), người dùng kết quả là ai, câu hỏi cần trả lời, trong/ngoài phạm vi, độ sâu, ràng buộc (chỉ-đọc, không mạng). Nếu người dùng đã nêu đủ thì không hỏi lại; nếu thiếu thì hỏi tối đa 2–3 câu quan trọng nhất (mục tiêu audit, độ sâu, deliverable), rồi làm tiếp với giả định ghi rõ.

### Pha 1 — Kiểm kê (inventory)
Chạy `scripts/audit_inventory.py <thư_mục>` để lấy bằng chứng cứng trong một lần: số file/LOC, manifest rỗng, trạng thái git (HEAD vs working tree), archive lồng nhau so với cây hiện tại, file trùng tên khác nội dung, đường dẫn tuyệt đối hard-code, dấu hiệu secret, skip marker của test, entry point. Đọc thêm README, tài liệu kiến trúc, lệnh test chính thức. Mở evidence ledger ngay từ đây. Với file lớn, lấy mẫu (`head`/`grep`) thay vì đọc cả.

### Pha 2 — Dựng bản đồ: system, lifecycle, interface, vòng phản hồi
Đọc `references/02-system-lifecycle-mapping.md`. Định nghĩa "system" trước khi đếm (ranh giới trách nhiệm có đầu vào/đầu ra, hợp đồng dữ liệu, quyết định riêng — không phải microservice). Loại ra khỏi số đếm: cấu hình/biến thể, registry entry, helper, snapshot lịch sử, artifact sinh ra, và ghi *vì sao không đếm*. Với mỗi lifecycle: thực thể, trigger, các bước, control point, failure/retry/rollback, nơi lưu state, graph Mermaid. Lập bảng interface xuyên lifecycle và nhận diện các **vòng khép kín** (runtime / nghiên cứu / phát triển...) cùng các định danh nối chúng (run_id, commit SHA, hash cấu hình).

### Pha 3 — Thăm dò theo chiều audit
Đọc `references/03-audit-dimensions.md` (13 chiều, mỗi chiều có câu hỏi, tín hiệu đỏ, cách lấy evidence; có bảng trọng số theo loại project). Không cần đi hết 13 chiều ở độ sâu như nhau: chạy chiều trọng yếu của loại project trước, các chiều còn lại ở mức quét nhanh, và ghi chiều nào *không xem* vào phần giới hạn của báo cáo.

### Pha 4 — Kiểm chứng bằng chạy thật
Đọc `references/04-verification-protocol.md`. Ghi môi trường, cài từ metadata sẵn có, chạy đúng lệnh test chính thức, phân loại lỗi (collection/import/env/logic), báo kết quả kèm *phạm vi cây đã test* (HEAD hay working tree bẩn), liệt kê test bị skip và lý do. Lập **ma trận claim–evidence**: mọi khẳng định của README/docs/audit cũ đối chiếu với bằng chứng tìm được. Khẳng định phủ định ("không thấy X") phải ghi phạm vi và cách tìm.

### Pha 5 — Finding và RCA
Đọc `references/05-rca-method.md`. Mỗi finding theo schema cố định: triệu chứng (kèm evidence ID) → nguyên nhân trực tiếp → nguyên nhân hệ thống → nguyên nhân quy trình (vì sao không ai phát hiện) → tác động → độ tin cậy → falsifier (quan sát nào sẽ bác bỏ finding này) → khuyến nghị theo tầng contain/fix/prevent/detect. Gộp các finding có chung nguyên nhân gốc thành *cụm nguyên nhân* (quan hệ nhiều-một).

### Pha 6 — Chấm mức độ, verdict và roadmap
Đọc `references/06-severity-and-readiness.md`. Gán P0–P3 theo tiêu chí, kết luận mức readiness từ rubric, rồi dựng roadmap thành các **gate theo thứ tự phụ thuộc**, mỗi gate có exit criteria kiểm chứng được, effort ước lượng (S/M/L) và điều kiện dừng. Mặc định chặn việc thêm tính năng mới trước khi cổng chốt-nguồn-sự-thật qua.

### Pha 7 — Tự kiểm và giao báo cáo
Đọc `references/08-self-check.md` và chạy hết danh sách tự kiểm (bài học từ việc audit ngược một báo cáo audit thực tế) trước khi giao. Viết báo cáo theo `references/07-report-template.md`. Trong khung chat chỉ trả lời: verdict, 3–5 finding quan trọng nhất, đường dẫn file báo cáo, và những gì chưa kiểm tra. Đừng dán cả báo cáo vào chat.

## Đầu ra mặc định

- `<TÊN_PROJECT>_AUDIT_RCA.md` theo template; kèm evidence ledger ở phụ lục (hoặc file `evidence-ledger.md` riêng nếu dài).
- Mermaid cho system map, từng lifecycle và đồ thị tổng; kiểm tra cú pháp trước khi giao.
- Giữ phần tóm tắt điều hành trong một trang. Phần chi tiết sắp theo chiều audit hoặc theo lifecycle, tuỳ cách đọc thuận hơn cho người nhận.
- Dùng ngôn ngữ của người yêu cầu. Giữ nguyên tên kỹ thuật (file, hàm, lệnh) đúng như trong project.

## Bẫy thường gặp (đã thấy ở audit thật)

- Kết luận "đã pass N test" mà không nói pass trên cây nào, lệnh nào, và đã dùng workaround gì.
- Số đếm "gọn đẹp" (ví dụ số system bằng đúng số lifecycle) không dựa trên quy tắc đếm viết trước; nghi là khớp ngược.
- Mô tả diagram bằng lời ("phân biệt bằng màu") nhưng mã diagram không có style tương ứng.
- Cột "root cause" chỉ lặp lại triệu chứng bằng lời khác.
- Mức ưu tiên trong bảng finding và trong roadmap mâu thuẫn nhau.
- Nhập khẩu finding của audit cũ mà không đánh dấu là *thông tin gián tiếp, chưa kiểm chứng lại*.
- Quên các chiều ngoài kiến trúc: bảo mật/secret, license, hiệu năng/chi phí, vận hành.
- Kết luận "chưa đạt" mà không có tiêu chí đạt là gì.

## Khi đối tượng không phải code

Với project dữ liệu/ML/nghiên cứu, thêm chiều **Measurement & claim validity** (baseline, đánh giá mù, thống kê, rò rỉ dữ liệu, metric proxy) ở độ sâu đầy đủ. Với tài liệu/quy trình, coi "lifecycle" là vòng đời của tài liệu/quyết định và chiều Documentation & Governance là trọng tâm. Với hạ tầng, đẩy chiều Reliability & Security lên đầu. Bảng trọng số nằm trong `references/03-audit-dimensions.md`.

## Mục lục tham chiếu

| File | Đọc khi |
|---|---|
| `references/01-scope-and-inventory.md` | Pha 0–1: chốt phạm vi, kiểm kê, mở evidence ledger |
| `references/02-system-lifecycle-mapping.md` | Pha 2: quy tắc đếm system/lifecycle, graph, interface, vòng khép kín |
| `references/03-audit-dimensions.md` | Pha 3: 13 chiều audit + trọng số theo loại project |
| `references/04-verification-protocol.md` | Pha 4: chạy build/test, ma trận claim–evidence |
| `references/05-rca-method.md` | Pha 5: schema finding, RCA 3 tầng, cụm nguyên nhân |
| `references/06-severity-and-readiness.md` | Pha 6: rubric P0–P3, readiness, gate roadmap |
| `references/07-report-template.md` | Pha 7: template báo cáo đầy đủ |
| `references/08-self-check.md` | Pha 7: danh sách tự kiểm trước khi giao |
| `references/09-worked-examples.md` | Khi cần ví dụ minh hoạ hoặc audit lại một báo cáo audit |
| `scripts/audit_inventory.py` | Pha 1: kiểm kê chỉ-đọc, in markdown hoặc `--json` |
