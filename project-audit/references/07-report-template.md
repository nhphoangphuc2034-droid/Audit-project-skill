# 07 — Template báo cáo audit (Pha 7)

Dùng đúng thứ tự mục này. Ngân sách độ dài là gợi ý; nội dung nào không có thì giữ tiêu đề và ghi "Không áp dụng — vì ..." để người đọc biết đã cân nhắc.

## Mục lục
- Khung báo cáo
- Hướng dẫn từng mục

---

## Khung báo cáo

```markdown
# <TÊN PROJECT> — Audit kiến trúc, RCA và lifecycle

## 0. Phạm vi và phương pháp   (≤ 15 dòng)
<khối khai báo phạm vi ở 01-scope-and-inventory.md mục 1>

## 1. Kết luận điều hành        (≤ 1 trang)
- Verdict readiness: R? — <1 câu>; bảng tiêu chí rút gọn
- Số đếm: N system, M lifecycle (quy tắc đếm: <1 câu>)
- 3–5 phát hiện quan trọng nhất (ID, mức, 1 câu)
- Điều đã được kiểm chứng / chưa (3–5 dòng)
- Ưu tiên đúng là: <việc đầu tiên>

## 2. Bản đồ system
<bảng system + plane + trách nhiệm + điểm vào>
### Không đếm thành system (và vì sao)

## 3. Lifecycle
<mỗi lifecycle: bản ghi + graph Mermaid>
### 3.x Ma trận system × lifecycle

## 4. Đồ thị tổng và vòng khép kín
<graph tổng có classDef; bảng interface; các vòng + định danh nối>

## 5. Finding và RCA
### 5.1 Bảng tổng hợp   (ID | Mức | Triệu chứng | Nguyên nhân gốc | Tác động | Khuyến nghị | Evidence)
### 5.2 Chi tiết P0/P1  (schema finding đầy đủ)
### 5.3 Cụm nguyên nhân

## 6. Kiểm chứng
### 6.1 Chạy build/test    (bảng 7 trường ở 04 mục 3)
### 6.2 Trạng thái repo / tái lập
### 6.3 Ma trận claim–evidence

## 7. Điểm mạnh              (có bằng chứng; không khen chung chung)

## 8. Roadmap theo gate       (theo 06 mục 4; kèm đồ thị phụ thuộc)

## 9. Giới hạn của audit      (chiều không xem, phạm vi các khẳng định phủ định, thông tin gián tiếp, workaround đã dùng)

## 10. Phán quyết cuối        (≤ 8 dòng)

## Phụ lục A — Evidence ledger
## Phụ lục B — Source map theo finding (finding → file:dòng)
```

## Hướng dẫn từng mục

**0. Phạm vi.** Không có phạm vi thì mọi "không thấy" đều mơ hồ. Ghi commit/hash, độ sâu, chiều không xem, môi trường.

**1. Điều hành.** Viết cuối cùng nhưng đặt đầu. Người ra quyết định chỉ đọc mục này; nó phải đứng được một mình. Verdict kèm tiêu chí, không phải ý kiến.

**2–3. System và lifecycle.** Quy tắc đếm có ở `02`. Đừng ép số system bằng số lifecycle. Mỗi lifecycle có graph.

**4. Đồ thị tổng.** Hai lớp (data-flow vs phản hồi/thay đổi) phải *thật sự* khác nhau trong mã Mermaid, không chỉ trong lời mô tả. Bảng interface trả lời: ai sở hữu schema, có version/validate không, lỗi thì fail thế nào.

**5. Finding.** Bảng tổng hợp để quét; chi tiết cho P0/P1; cụm nguyên nhân để thấy cấu trúc. Mỗi dòng có evidence ID. Finding nhập khẩu từ audit cũ ghi *"gián tiếp"* nếu chưa kiểm chứng lại.

**6. Kiểm chứng.** Mọi con số test có đủ bối cảnh (cây, lệnh, môi trường, workaround, phạm vi áp dụng). Ma trận claim–evidence dùng nhãn VERIFIED/OBSERVED/INFERRED/UNKNOWN/CONTRADICTED.

**7. Điểm mạnh.** Mỗi điểm mạnh nêu cơ chế cụ thể và nơi thấy (ví dụ "hash-chain ledger có test xác minh chuỗi [E-031]"). Điểm mạnh được hiệu chỉnh bằng giới hạn của nó (ví dụ "tamper-evident, không tamper-proof").

**8. Roadmap.** Gate theo phụ thuộc, có exit criteria và điều kiện dừng. Cuối có gate đóng vòng.

**9. Giới hạn.** Phần này làm báo cáo đáng tin hơn. Liệt kê: chiều bỏ qua, nơi chỉ đọc mà không chạy, các workaround, các khẳng định phủ định và cách tìm, nguồn gián tiếp.

**10. Phán quyết cuối.** Nhắc lại verdict + ưu tiên đúng + điều không nên làm bây giờ.

**Phụ lục A.** Bảng evidence ID (xem `01` mục 6). Với audit dài, tách thành file riêng và link từ báo cáo.

**Phụ lục B.** Mỗi finding một dòng: `F-03 → pkg/pyproject.toml; tests/test_a.py:2; E-002, E-003`. Khác với "source map theo thư mục", bảng này cho phép kiểm tra lại từng finding.

## Giọng văn và định dạng

- Câu khẳng định đứng được mà không cần "có vẻ", nhưng mọi khẳng định yếu thì gắn nhãn mức tri thức.
- Một ý một câu; số liệu kèm đơn vị và phạm vi.
- Dùng bảng khi nội dung nhiều chiều (finding, interface, tiêu chí); dùng văn xuôi cho lập luận.
- Giữ tên kỹ thuật đúng như trong project; ngôn ngữ còn lại theo người yêu cầu.
