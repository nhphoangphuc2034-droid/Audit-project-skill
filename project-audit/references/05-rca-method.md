# 05 — Finding và RCA (Pha 5)

## Mục lục
1. Schema finding
2. RCA ba tầng
3. Kỹ thuật 5 Whys và quy tắc dừng
4. Cụm nguyên nhân (quan hệ nhiều-một)
5. Khuyến nghị bốn tầng
6. Độ tin cậy và falsifier
7. Ví dụ viết lại sâu hơn
8. Lỗi RCA hay gặp

---

## 1. Schema finding

Dùng đúng các trường này cho mọi finding P0/P1 (P2/P3 có thể dùng bản rút gọn trong bảng):

```markdown
### F-03 — <tiêu đề ngắn, nêu hiện tượng>  [P1 · Dimension D1 · Confidence High]
**Triệu chứng (quan sát được):** ... [E-004, E-011]
**Nguyên nhân trực tiếp:** điều gì sinh ra triệu chứng
**Nguyên nhân hệ thống:** cấu trúc/thiết kế nào cho phép nó xảy ra
**Nguyên nhân quy trình:** vì sao không gate/người nào phát hiện
**Tác động:** ai/cái gì bị ảnh hưởng, khi nào, mức nào (so sánh: bình thường vs sự cố)
**Khả năng xảy ra:** thường xuyên | thỉnh thoảng | hiếm — và vì sao
**Độ tin cậy:** High/Med/Low — lý do (đã chạy lại? chỉ đọc?)
**Falsifier:** quan sát nào sẽ bác bỏ finding này
**Khuyến nghị:** Contain / Fix / Prevent / Detect (xem mục 5)
**Tiêu chí chấp nhận:** lệnh/điều kiện kiểm chứng được khi đã sửa
**Phụ thuộc / chặn:** F-xx, Gate n
**Effort:** S | M | L
```

Tiêu đề nêu *hiện tượng*, không nêu giải pháp. Mỗi finding một ID ổn định để roadmap, SPEC và test viện dẫn.

## 2. RCA ba tầng

| Tầng | Câu hỏi | Ví dụ |
|---|---|---|
| Trực tiếp | Cái gì ngay lập tức làm xuất hiện triệu chứng? | Archive lồng chỉ có 9/12 module |
| Hệ thống | Cấu trúc/thiết kế nào cho phép chuyện đó, và sẽ lặp lại ở đâu khác? | Không có artifact phát hành chuẩn; snapshot nằm cạnh cây đang sống |
| Quy trình | Vì sao không có gate/người/phản hồi nào bắt được? | Không có bước release gắn version + commit + hash; không CI trên checkout sạch |

Chỉ khi chạm tầng *hệ thống* hoặc *quy trình* thì mới đặt được **guard** (cơ chế ngăn tái diễn). Dừng ở tầng trực tiếp chỉ cho ra vá víu.

## 3. Kỹ thuật 5 Whys và quy tắc dừng

Đi từ triệu chứng, hỏi "vì sao" lặp lại. Dừng khi thoả **cả ba**:
1. Nguyên nhân hiện tại là một **quyết định/cấu trúc/thiếu sót có thể thay đổi** (không phải "tác giả sơ suất" hay "sự cố ngẫu nhiên").
2. Có thể thiết kế một **guard kiểm tra được** (test, CI gate, schema, rule review) nhắm vào nó.
3. **Phép thử phản thực tế**: nếu nguyên nhân này không tồn tại, triệu chứng có biến mất không? Và nó có giải thích được các trường hợp *không* bị lỗi không?

Đừng dừng khi bước "vì sao" mới chỉ diễn đạt lại triệu chứng bằng từ khác. Đừng đi quá xa tới "con người dễ sai" — hãy dừng ở thiếu sót của quy trình.

## 4. Cụm nguyên nhân

Nhiều finding thường chung một nguyên nhân gốc. Sau khi viết hết finding, gom lại:

| Cụm | Nguyên nhân gốc chung | Finding thuộc cụm |
|---|---|---|
| C-A Không có nguồn sự thật cho phát hành | Không quy trình release/manifest; cây làm việc là "release" mặc định | F-02, F-03, F-04, F-10 |
| C-B Control chỉ là khả năng, không phải cưỡng chế | Mặc định mềm, độc lập tự khai | F-07, F-08 |

Roadmap nên giải quyết theo cụm (một thay đổi sửa nhiều finding) thay vì từng finding một.

## 5. Khuyến nghị bốn tầng

Mỗi khuyến nghị gồm đủ tầng thích hợp, từ rẻ đến bền:
- **Contain** — hạn chế thiệt hại ngay (đánh dấu archive là lịch sử, ghi cảnh báo "kết quả offline" vào báo cáo).
- **Fix** — sửa triệu chứng cụ thể (viết `pyproject.toml`, bỏ đường dẫn tuyệt đối).
- **Prevent** — chặn tái diễn ở nguyên nhân hệ thống/quy trình (CI trên checkout sạch, gate phát hành, fail-fast ở chế độ confirmatory).
- **Detect** — nếu vẫn tái diễn thì bắt sớm (test hợp đồng, kiểm tra manifest, cảnh báo drift tài liệu).

Khuyến nghị phải đủ cụ thể để một agent hoặc người khác thực hiện và kiểm chứng được qua tiêu chí chấp nhận.

## 6. Độ tin cậy và falsifier

- **High:** đã chạy lại/đã đọc trực tiếp mã và kết quả khớp; ít có cách giải thích khác.
- **Medium:** quan sát nhất quán nhưng chưa chạy, hoặc có một giải thích cạnh tranh.
- **Low:** suy luận từ tín hiệu gián tiếp; cần điều tra tiếp.

Falsifier là một câu có thể kiểm tra: "Nếu `grep` cho thấy runtime import module X thì finding F-11 sai." Falsifier giúp finding trở thành giả thuyết kiểm chứng được thay vì phán xét.

## 7. Ví dụ viết lại sâu hơn

**Bản nông (finding A):** Triệu chứng "artifact/version không đồng nhất". Root cause ghi: "working tree có 12 module; zip lồng chỉ có 9". → Đây là *triệu chứng đo được*, chưa phải nguyên nhân.

**Bản sâu hơn:**
- Trực tiếp: zip lồng trong repo là bản đóng gói cũ, thiếu ba module mới thêm.
- Hệ thống: repo không phân biệt artifact phát hành với snapshot lịch sử; không có manifest gắn version ↔ commit ↔ hash; README không theo kịp tính năng mới.
- Quy trình: không có bước release hay CI nào xác nhận "artifact == cây tại tag"; người nhận không có cách tự kiểm tra.
- Guard: manifest (`version`, `commit`, SHA-256, môi trường) sinh tự động khi đóng gói + CI so sánh danh sách module của artifact với cây tại tag.
- Falsifier: nếu nhóm xác nhận zip chỉ là lưu trữ lịch sử và không ai phân phối nó, mức độ hạ từ P1 xuống P3 (nhưng vẫn cần ghi nhãn "historical").

**Bản nông (finding B):** "Không kết luận được phương pháp mới tốt hơn baseline" — root cause ghi "thí nghiệm thử chạy trên backend giả".
**Bản sâu hơn:** Trực tiếp: dữ liệu hiện có là offline/exploratory. Hệ thống: harness và phép đo được xây trước khi có endpoint chính được đánh giá mù. Quy trình: không có *gate* chặn việc đưa ra claim hiệu quả khi chưa qua đánh giá confirmatory. Guard: mỗi claim trong tài liệu bắt buộc gắn nhãn mức bằng chứng (engineering/exploratory/confirmatory) và trỏ run ID.

## 8. Lỗi RCA hay gặp

- Cột "root cause" chỉ nhắc lại triệu chứng.
- Đổ lỗi cho cá nhân thay vì thiếu sót quy trình.
- Tin vào một nguyên nhân duy nhất khi có nhiều yếu tố góp phần (ghi *contributing factors*).
- Không phân biệt nguyên nhân đã xác minh và giả thuyết (dùng nhãn độ tin cậy).
- Khuyến nghị chỉ "viết thêm tài liệu/thêm test" mà không nói test kiểm cái gì.
- Finding không có tiêu chí chấp nhận nên không biết khi nào đã xong.
