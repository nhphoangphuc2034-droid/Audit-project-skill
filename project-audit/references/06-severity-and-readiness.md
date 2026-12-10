# 06 — Mức độ nghiêm trọng, readiness và roadmap (Pha 6)

## Mục lục
1. Rubric P0–P3
2. Ưu tiên và thứ tự thực hiện là hai thứ khác nhau
3. Rubric readiness
4. Dựng roadmap theo gate
5. Ví dụ gate chung

---

## 1. Rubric P0–P3

Chấm theo **tác động × khả năng xảy ra × khó phát hiện**, rồi đối chiếu bảng dưới. Ghi tiêu chí đã dùng cạnh mỗi mức trong báo cáo để người đọc hiểu vì sao.

| Mức | Tiêu chí | Ví dụ chung |
|---|---|---|
| **P0 Blocker** | Làm mất dữ liệu/lộ bí mật; làm kết luận chính sai mà không ai biết; không thể dựng/chạy dự án; vi phạm pháp lý/license nghiêm trọng | Secret thật trong repo; kết quả kiểm tra giả báo "đạt" |
| **P1 Cao** | Làm kết quả/claim không đáng tin, hoặc chặn người khác tái lập/phát hành; sẽ gây hại chắc chắn khi dùng thật | Manifest rỗng; không có endpoint đánh giá độc lập; cây bẩn không biết cái gì là "bản chấp nhận" |
| **P2 Trung bình** | Tích luỹ rủi ro hoặc ma sát; gây nhầm lẫn/lệch dữ liệu nhưng có workaround | Hai registry song song; metric proxy không hiệu chuẩn; log phân tán |
| **P3 Thấp** | Nhận thức, thẩm mỹ, nhỏ lẻ; sửa lúc rảnh | Tài liệu cũ chưa đánh dấu; tên không nhất quán |

Một finding có thể được **nâng mức do gating** (mục 2).

## 2. Ưu tiên và thứ tự thực hiện là hai thứ khác nhau

- **Ưu tiên (P0–P3)** nói *điều gì quan trọng nếu không sửa*.
- **Thứ tự (sequence)** suy ra từ đồ thị phụ thuộc: cái gì phải xong trước thì cái khác mới kiểm chứng được.

Quy trình:
1. Vẽ đồ thị phụ thuộc giữa các finding/gate (A chặn B).
2. Nếu một mục mức thấp **chặn** một mục mức cao (ví dụ "tách vai độc lập" P2 là điều kiện của "đánh giá confirmatory" P1), gắn cờ `gating` và xếp nó vào gate *trước*, hoặc nâng mức lên bằng nhau.
3. Kiểm tra cuối: bảng finding và roadmap không được mâu thuẫn (mục P2 xuất hiện trong gate P1 phải có lời giải thích gating).

## 3. Rubric readiness

Chọn thang phù hợp loại project; thang dưới là mặc định. Verdict = **mức cao nhất mà mọi tiêu chí bắt buộc đều đạt**; báo cáo luôn kèm bảng tiêu chí đạt/không đạt.

| Mức | Ý nghĩa | Tiêu chí bắt buộc (rút gọn) |
|---|---|---|
| R0 Prototype | Chạy được trên máy tác giả | — |
| R1 Internal-usable | Người cùng nhóm chạy được theo hướng dẫn | Cài/chạy từ clean checkout theo README; test chính thức chạy được; entry point chuẩn được ghi |
| R2 Reproducible | Người ngoài tái lập được kết quả | R1 + manifest/phụ thuộc ghim + CI trên môi trường sạch + artifact/version gắn commit + không đường dẫn tuyệt đối + cây sạch tại tag |
| R3 Release-ready | Có thể phát hành/bàn giao | R2 + API/hợp đồng ổn định có test + tài liệu khớp hiện trạng + không secret + license rõ + quy trình release |
| R4 Evidence-ready (project nghiên cứu/ML) | Có thể chạy thí nghiệm xác nhận | R2 + endpoint chính chốt trước + đánh giá độc lập/mù + actor tách biệt được cưỡng chế + bằng chứng gắn run ID |
| R5 Production-ready (service) | Có thể vận hành thật | R3 + quan sát/alert + rollback + bảo mật đã rà + SLO/chi phí đo được |

Ví dụ trình bày:

| Tiêu chí | Đạt? | Evidence |
|---|:-:|---|
| Cài từ clean checkout | ✗ | E-007 (manifest 0 byte) |
| Test chính thức chạy | ✓ có điều kiện | E-012 |
| Cây sạch tại tag | ✗ | E-001 |
| **Verdict** | **R1 (chưa R2)** | |

Verdict nên kèm câu: "Ưu tiên đúng không phải thêm tính năng mà là đạt R2 trước."

## 4. Dựng roadmap theo gate

Mỗi gate là một **mốc có điều kiện thoát kiểm chứng được**, sắp theo phụ thuộc:

```markdown
### Gate N — <tên> (ưu tiên P?, phụ thuộc Gate M)
**Mục tiêu:** một câu
**Việc:** danh sách đánh số, mỗi việc trỏ finding F-xx
**Exit criteria:** lệnh/artifact kiểm tra được (ví dụ "CI xanh trên clean checkout", "manifest có version+commit+sha256")
**Effort:** S | M | L (ước lượng thô)
**Điều kiện dừng / re-plan:** khi nào dừng và nghĩ lại (ví dụ "nếu >30% test cần viết lại thì họp lại phạm vi")
**Chủ sở hữu đề xuất:** vai trò (không cần tên người)
```

Quy tắc dựng:
- **Gate 0 luôn là "chốt nguồn sự thật":** quyết định trạng thái cây (commit hoặc revert), xác định artifact chuẩn, dựng build/CI sạch. Mọi thứ sau đó dựa vào đây.
- Gom việc theo **cụm nguyên nhân** (một thay đổi sửa nhiều finding).
- Đặt **đo lường/đánh giá trước khi tối ưu**: không tune cơ chế khi chưa có phép đo tin cậy.
- Cuối roadmap luôn có **gate đóng vòng**: mỗi kết luận trỏ tới run/commit/hash; mỗi RCA thành SPEC có tiêu chí chấp nhận và falsifier; chọn nguồn tri thức chuẩn.
- Không đưa tính năng mới vào roadmap trước khi gate chốt-nguồn-sự-thật qua, trừ khi người dùng yêu cầu rõ và chấp nhận rủi ro.

## 5. Ví dụ gate chung

| Gate | Nội dung điển hình |
|---|---|
| 0 — Chốt nguồn sự thật | commit/revert cây bẩn; artifact chuẩn + manifest; metadata build; sửa đường dẫn tuyệt đối; CI sạch |
| 1 — Chuẩn hoá giao diện | facade chạy thống nhất; registry chung; hợp đồng dispatcher; schema sự kiện/định danh; cưỡng chế control quan trọng |
| 2 — Chốt đo lường | endpoint chính + rubric; người chấm độc lập/mù; hiệu chuẩn metric proxy trên dữ liệu thật |
| 3 — Xác nhận | chạy trên dữ liệu mới, baseline công bằng, quy tắc dừng, báo cáo kèm khoảng tin cậy |
| 4 — Đóng vòng | claim ↔ run ↔ commit; RCA → SPEC → test; một nguồn tri thức; cập nhật kiến trúc |

Thứ tự trên áp cho project nghiên cứu/ML; với service thông thường thay gate 2–3 bằng "độ tin cậy & vận hành" và "bảo mật & hiệu năng".
