# 08 — Tự kiểm trước khi giao báo cáo (Pha 7)

Danh sách này sinh ra từ việc audit ngược một báo cáo audit thật (xem `09-worked-examples.md`). Mỗi mục là một lỗi *đã thực sự xảy ra*. Chạy hết danh sách; mục nào chưa đạt thì sửa hoặc ghi vào "Giới hạn".

## A. Bằng chứng và truy vết
- [ ] Mỗi finding P0/P1 có ≥ 1 evidence ID trỏ tới lệnh đã chạy hoặc `path:dòng`.
- [ ] Source map có bảng *theo finding* (finding → file:dòng), không chỉ theo thư mục.
- [ ] Mọi con số trong báo cáo (số system, số test, số biến thể...) lần ngược được về một lệnh/đếm cụ thể.
- [ ] Khẳng định phủ định ("không thấy X") ghi phạm vi tìm + cách tìm.
- [ ] Finding/claim nhập từ audit cũ hoặc tài liệu khác được đánh dấu *gián tiếp* nếu chưa tự kiểm chứng.
- [ ] Mức tri thức (VERIFIED/OBSERVED/INFERRED/UNKNOWN) xuất hiện ở mọi khẳng định quan trọng.

## B. Đếm và bản đồ
- [ ] Quy tắc đếm system và lifecycle viết ra *trước* con số; không có cặp số "tròn đẹp" khớp mà chưa kiểm.
- [ ] Có mục "Không đếm thành system" kèm lý do từng dòng.
- [ ] System được gắn plane; system governance không bị nhầm là nằm trên đường chạy runtime.
- [ ] Ranh giới system đã đối chiếu với đồ thị phụ thuộc (ghi phương pháp).
- [ ] Văn bản mô tả diagram khớp với mã Mermaid (đặc biệt: "phân biệt bằng màu" ⇒ có `classDef`/`linkStyle`).
- [ ] Đã render/kiểm cú pháp mọi Mermaid.
- [ ] Đã kiểm tên registry/dispatcher so với hành vi thật.

## C. RCA
- [ ] Cột nguyên nhân không chỉ lặp lại triệu chứng; đã đi tới tầng hệ thống/quy trình ở finding P0/P1.
- [ ] Mỗi finding P0/P1 có độ tin cậy và falsifier.
- [ ] Đã gom cụm nguyên nhân; roadmap sửa theo cụm.
- [ ] Mỗi khuyến nghị có tiêu chí chấp nhận kiểm chứng được.

## D. Mức độ, verdict, roadmap
- [ ] Rubric P0–P3 nêu ra trong báo cáo; có thể lần ra vì sao mỗi finding ở mức đó.
- [ ] Bảng finding và roadmap không mâu thuẫn về ưu tiên; mục thấp-chặn-cao đã gắn cờ gating.
- [ ] Verdict readiness suy ra từ bảng tiêu chí đạt/không đạt hiển thị trong báo cáo.
- [ ] Mỗi gate có exit criteria, effort S/M/L, điều kiện dừng/re-plan.
- [ ] Gate đầu tiên là chốt nguồn sự thật; không có tính năng mới trước nó (trừ khi người dùng yêu cầu rõ).

## E. Kiểm chứng
- [ ] Mỗi kết quả test có đủ bảy trường (cây, lệnh, môi trường, workaround, kết quả, phân loại lỗi, hệ quả).
- [ ] Không gán kết quả của working tree bẩn cho HEAD hay cho archive.
- [ ] Lỗi collection/env và lỗi logic được đếm riêng.
- [ ] Test skip được liệt kê và nêu vùng không được kiểm vì skip.
- [ ] Workaround đã gỡ và có bằng chứng đã gỡ.
- [ ] Phân biệt engineering evidence (harness) với outcome evidence (chất lượng/hiệu quả).

## F. Độ phủ chiều audit
- [ ] Đã xét hoặc nêu rõ "không xem": bảo mật/secret, license/phụ thuộc, hiệu năng/chi phí, vận hành/độ tin cậy.
- [ ] Đã xét chiều measurement & claim validity nếu project đưa ra claim về chất lượng/hiệu quả.
- [ ] Phần "Giới hạn của audit" liệt kê chiều bỏ qua, nơi chỉ đọc, workaround, nguồn gián tiếp.

## G. Trình bày
- [ ] Tóm tắt điều hành ≤ 1 trang và đứng một mình được.
- [ ] Điểm mạnh có cơ chế cụ thể + giới hạn của nó.
- [ ] Trả lời trong chat gồm verdict, 3–5 finding chính, đường dẫn file, điều chưa kiểm tra (không dán nguyên báo cáo).
- [ ] Ngày, đối tượng (commit/hash), người/công cụ audit được ghi ở đầu báo cáo.
