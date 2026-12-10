# 04 — Kiểm chứng bằng chạy thật (Pha 4)

## Mục lục
1. Nguyên tắc
2. Quy trình chạy build/test
3. Cách báo cáo kết quả test
4. Phân tích test bị skip và test giả
5. Ma trận claim–evidence
6. Khẳng định phủ định ("không thấy X")
7. Khi không chạy được

---

## 1. Nguyên tắc

Chạy được thì chạy, vì đọc code chỉ cho `OBSERVED` còn chạy mới cho `VERIFIED`. Nhưng một lần chạy chỉ có nghĩa trong *bối cảnh của nó*: cây nào, lệnh nào, môi trường nào, đã can thiệp gì. Báo cáo thiếu bối cảnh này sẽ bị đọc quá mức (ví dụ gán "120 test OK" cho commit HEAD trong khi thực tế chạy trên working tree bẩn).

## 2. Quy trình chạy build/test

1. **Ghi môi trường:** OS, phiên bản runtime/ngôn ngữ, công cụ có sẵn, có mạng không. (`python3 --version`, `node --version`, `git --version`.)
2. **Làm việc trên bản sao** khi có thể (ví dụ `cp -r` vào thư mục tạm) để không làm bẩn đối tượng audit. Nếu chạy tại chỗ, ghi lại `git status --porcelain` trước và sau.
3. **Thử cài từ metadata sẵn có** (clean venv/`npm ci`/...) — không bổ sung thủ công. Ghi kết quả. Đây là phép thử trực tiếp cho chiều D2.
4. **Chạy đúng lệnh test chính thức** trong README/CI. Ghi exit code và dòng tóm tắt.
5. **Nếu thất bại, phân loại trước khi kết luận:**
   - *collection/import error* (không nạp được test: thiếu path, thiếu phụ thuộc) — vấn đề đóng gói/môi trường, không phải bằng chứng test logic fail;
   - *environment error* (thiếu file, quyền, mạng, đường dẫn tuyệt đối của máy tác giả);
   - *logic failure* (assertion sai).
   Đếm riêng từng loại; số "9 lỗi collection" khác hẳn "9 test logic fail".
6. **Lần chạy thứ hai có workaround tối thiểu** (đặt biến môi trường, tạo alias đường dẫn tạm) *chỉ để biết phần logic có đạt không*. Khai báo workaround chính xác, và coi kết quả là có điều kiện.
7. **Gỡ workaround** và chứng minh đã gỡ (`git status --porcelain` sạch như trước, alias không còn).
8. **Smoke test đầu-cuối** cho entry point chính nếu rẻ: chạy một ví dụ nhỏ qua CLI/API, quan sát output thật.
9. **Chạy lại một lần** nếu nghi flaky và chi phí thấp; ghi nếu kết quả khác nhau.

## 3. Cách báo cáo kết quả test

Mỗi kết quả luôn có đủ bảy trường:

| Trường | Ví dụ |
|---|---|
| Cây đã test | working tree trên HEAD `e7361b0` (3 modified, 4 untracked) |
| Lệnh | `PYTHONPATH=src:tests python3 -m unittest discover -s tests` |
| Môi trường | Python 3.11, Linux, không mạng |
| Workaround | alias thư mục fixture `/home/dev/data/...` → thư mục tạm; đã gỡ |
| Kết quả | 120 tests, OK, 4 skipped |
| Phân loại lỗi (nếu có) | 9 lỗi collection do import path (lệnh `pytest` trực tiếp) |
| Hệ quả cho kết luận | KHÔNG áp cho HEAD hay archive lồng; không chứng minh chất lượng đầu ra |

Một câu mẫu đúng: "Trên working tree bẩn (HEAD + 3 file sửa), với alias fixture tạm đã gỡ, lệnh chính thức cho 120 OK/4 skipped; kết quả không tự động áp dụng cho commit HEAD."

## 4. Phân tích test bị skip và test giả

- Liệt kê mọi test skip, nhóm theo lý do (thiếu phụ thuộc, cần mô hình/mạng, bị vô hiệu). Nói rõ vùng nào *không được test* vì skip (ví dụ tích hợp với mô hình thật).
- Phân biệt tầng test: đơn vị / hợp đồng / tích hợp / đầu-cuối / backend thật. Test chạy trên backend giả (fake/mocked) chứng minh *harness nhất quán*, không chứng minh hành vi thật.
- Đọc mẫu vài test: assertion có đủ mạnh không, có kiểm tra đường lỗi không, fixture có hermetic (không phụ thuộc máy, giờ, mạng) không.
- Độ phủ: chỉ báo nếu đo được; nếu không, ghi `UNKNOWN`, không suy ra từ số lượng test.

## 5. Ma trận claim–evidence

Lập một bảng cho các khẳng định *đáng kể* mà project hoặc báo cáo trước đó đưa ra. Nguồn claim: README, tài liệu kiến trúc, comment/docstring, `--help`, commit message, báo cáo evidence/audit cũ, slide/blog nếu có.

| # | Claim (nguồn) | Loại | Bằng chứng tìm được | Mức | Khoảng trống |
|---|---|---|---|---|---|
| C1 | "Tách vai generator/critic/judge" (README:42) | control | Có lớp `RoleConfig`; đường mặc định dùng cùng callback | OBSERVED | Chưa cưỡng chế; chưa có dữ liệu danh tính model |
| C2 | "Phương pháp mới tốt hơn baseline" (báo cáo kết quả) | hiệu quả | Thí nghiệm thử dùng backend giả | — (không đủ) | Cần dữ liệu thật + chấm độc lập |
| C3 | "Hash-chain ledger" | toàn vẹn | Test xác minh chuỗi | VERIFIED | Chỉ tamper-evident, không tamper-proof |

Quy tắc: mỗi dòng phải ra một trong `VERIFIED / OBSERVED / INFERRED / UNKNOWN / CONTRADICTED`. `CONTRADICTED` khi bằng chứng cho thấy claim sai. Nhập khẩu claim hoặc finding từ audit cũ thì ghi rõ "gián tiếp, chưa kiểm chứng lại" nếu không tự xác minh.

## 6. Khẳng định phủ định

"Không thấy X" là khẳng định mạnh và dễ sai. Luôn ghi: *phạm vi tìm* (thư mục nào), *cách tìm* (lệnh grep/pattern), *kết quả*. Ví dụ: "Không thấy mã runtime nào import `legacy_cache` trong `src/` (`grep -rn legacy_cache src/` → 0 kết quả)". Nếu chỉ đọc các entry point mà không grep toàn cây, nói thẳng như vậy; đừng khái quát thành "không có".

## 7. Khi không chạy được

Không có mạng/quyền/phụ thuộc: kiểm chứng tĩnh (đọc, grep) và đánh dấu `OBSERVED`. Nêu rõ lệnh người dùng nên chạy để nâng lên `VERIFIED`, kèm kết quả mong đợi. Không điền kết quả chạy từ trí nhớ hoặc suy luận.
