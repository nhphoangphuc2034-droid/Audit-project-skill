# 01 — Chốt phạm vi và kiểm kê (Pha 0–1)

## Mục lục
1. Khai báo phạm vi
2. Câu hỏi làm rõ (tối đa 2–3)
3. Phân loại project
4. Kiểm kê: script + lệnh bổ sung
5. Tìm entry point và đường chạy chính
6. Evidence ledger

---

## 1. Khai báo phạm vi

Viết khối này ở đầu báo cáo, trước mọi phát hiện. Lý do: người đọc cần biết *audit này nhìn vào đâu* thì mới hiểu "không thấy" nghĩa là gì.

```markdown
**Đối tượng:** <đường dẫn / repo / zip> @ <commit SHA hoặc hash thư mục> (cây sạch | bẩn: n mục)
**Ngày audit / người audit / độ sâu:** <YYYY-MM-DD> / <tên> / Quick | Standard | Deep
**Người dùng kết quả:** <ai sẽ ra quyết định gì từ báo cáo>
**Câu hỏi audit:** 1) ... 2) ... 3) ...
**Trong phạm vi:** <thư mục, hệ thống, tài liệu>
**Ngoài phạm vi (không xem):** <liệt kê rõ, kể cả chiều audit bỏ qua>
**Ràng buộc:** chỉ-đọc | không mạng | không có credential | thời gian giới hạn
**Môi trường chạy:** OS, phiên bản ngôn ngữ/runtime, công cụ có/không
**Giả định:** <điều đã tự quyết khi người dùng chưa nói>
```

Nếu đối tượng không phải git repo, ghi hash của thư mục (ví dụ hash danh sách `path + sha256` đã sắp xếp) hoặc hash file archive để kết quả audit gắn được vào một trạng thái cụ thể.

## 2. Câu hỏi làm rõ

Chỉ hỏi khi câu trả lời làm đổi cách audit. Chọn trong:

1. **Mục tiêu**: audit để quyết định điều gì (nhận bàn giao, phát hành, đầu tư, dọn nợ kỹ thuật, kiểm tra tính khoa học của kết quả)? Mục tiêu quyết định trọng số các chiều.
2. **Độ sâu**: Quick / Standard / Deep; có được chạy test/build không?
3. **Deliverable**: một báo cáo Markdown, kèm graph Mermaid, kèm roadmap/SPEC cho agent thực thi?

Nếu người dùng bảo "cứ làm đi" hoặc đã mô tả đủ, chọn mặc định Standard + báo cáo Markdown và ghi giả định vào phạm vi.

## 3. Phân loại project

Gắn một hoặc hai nhãn; nhãn quyết định bảng trọng số ở `03-audit-dimensions.md`.

| Nhãn | Dấu hiệu |
|---|---|
| Library/SDK | có manifest publish được, API công khai, ví dụ sử dụng |
| Service/App | có entry point chạy lâu, cấu hình triển khai, giao diện/HTTP/CLI cho người dùng cuối |
| Data/ML | dataset, notebook, huấn luyện/đánh giá, model artifact, metric |
| Research/Experiment | giả thuyết, preregistration, protocol, baseline, báo cáo kết quả |
| Infra/DevOps | IaC, pipeline, container, cấu hình môi trường |
| Docs/Process | chủ yếu tài liệu, quy trình, spec, quyết định |
| Monorepo hỗn hợp | nhiều nhãn trên; audit từng khối rồi audit ranh giới giữa chúng |

## 4. Kiểm kê

### 4.1 Script (khuyến nghị chạy đầu tiên)
```bash
python3 <skill>/scripts/audit_inventory.py <thư_mục_project>          # markdown
python3 <skill>/scripts/audit_inventory.py <thư_mục_project> --json    # máy đọc
```
Script chỉ đọc. Nó báo: số file/LOC, manifest/lockfile/CI/meta có hay không, file 0 byte (đặc biệt manifest rỗng), git HEAD và working tree bẩn, binary/DB bị track, archive lồng nhau so với thư mục anh em (nghi *stale*), file trùng tên khác nội dung, đường dẫn tuyệt đối hard-code, dấu hiệu secret (đã che giá trị), skip marker của test, TODO/FIXME, gợi ý entry point. Mỗi tín hiệu cần được xác minh bằng cách mở file thật trước khi thành finding.

### 4.2 Lệnh bổ sung theo nhu cầu
```bash
git -C <root> log --oneline -n 20           # nhịp thay đổi, thông điệp commit
git -C <root> status --porcelain            # cây bẩn: ghi cả file untracked
git -C <root> shortlog -sn | head           # ai đóng góp (bus factor)
find <root> -name "*.zip" -o -name "*.tar*" # archive lồng
grep -rIn --include="*.py" -E "^(from|import) " <root>/src | head -200   # đồ thị import thô
grep -rIl "<tên_registry>" <root> | head    # ai dùng registry/dispatcher này
```
Đừng `cat` file lớn hay nhị phân; dùng `wc -c`, `head`, `grep`, và công cụ chuyên cho PDF/docx/xlsx khi gặp (xem skill đọc file tương ứng).

### 4.3 Đọc tài liệu theo thứ tự
README → tài liệu kiến trúc/ADR → hướng dẫn đóng góp → changelog → spec/plan → báo cáo audit/evidence cũ. Với mỗi tài liệu, ghi *ngày và phiên bản nó mô tả* để đo drift ở chiều Documentation.

## 5. Tìm entry point và đường chạy chính

Entry point thật là nơi quyết định "project này làm gì khi chạy". Tìm theo thứ tự: `__main__`/CLI, console_scripts/`bin`, Makefile/Taskfile target, workflow CI, Dockerfile `CMD`, script trong thư mục `scripts/`/`sandbox/`/`examples/`. Với mỗi entry point ghi: lệnh gọi, input, output, nó đi qua những module nào. Nếu có nhiều runner song song làm việc gần giống nhau, đó là một finding kiến trúc (không có entry point chuẩn).

Với registry/dispatcher (bảng tên → hàm), kiểm tra *tên có đúng với hành vi không*: mục `x_graph` trong registry có thật sự chạy cả chuỗi graph hay chỉ gọi một hàm phân tích? Đây là loại lỗi hợp đồng API khó thấy (xem chiều D4).

## 6. Evidence ledger

Lập ngay ở Pha 1, tiếp tục điền suốt audit. Mỗi hàng:

| ID | Loại | Nội dung / lệnh | Kết quả / trích dẫn ngắn | Vị trí | Cây/commit |
|---|---|---|---|---|---|
| E-001 | cmd | `git status --porcelain` | 7 mục bẩn (modified 3, untracked 4) | — | HEAD e69613a |
| E-002 | file | `pyproject.toml` | 0 byte | `pkg/pyproject.toml` | working tree |
| E-003 | code | hard-code `/home/dev/data/...` | 3 test fixture | `tests/test_a.py:2` | working tree |

Quy ước: ID tăng dần, không tái sử dụng; trích dẫn ngắn (<15 từ) hoặc số liệu, không dán đoạn dài; kết quả chạy ghi cả exit code; secret thì che giá trị. Finding và ma trận claim–evidence chỉ viện dẫn ID, nhờ đó người đọc lần ngược được từ kết luận về bằng chứng.
