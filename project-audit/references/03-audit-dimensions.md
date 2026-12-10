# 03 — 13 chiều audit (Pha 3)

## Mục lục
- Bảng trọng số theo loại project
- D1 Artifact & version integrity
- D2 Build, packaging, reproducibility
- D3 Kiến trúc & ranh giới
- D4 Interface & hợp đồng
- D5 Tính đúng & chất lượng test
- D6 Cưỡng chế control & tính độc lập
- D7 Dữ liệu, state, provenance
- D8 Measurement & claim validity
- D9 Bảo mật, quyền riêng tư, license, phụ thuộc
- D10 Độ tin cậy & vận hành
- D11 Hiệu năng & chi phí
- D12 Tài liệu & tri thức
- D13 Governance & quy trình

Cách dùng: mỗi chiều có **câu hỏi thăm dò**, **tín hiệu đỏ**, **cách lấy evidence**. Chạy chiều trọng yếu (●) trước và sâu; chiều ○ quét nhanh; chiều – có thể bỏ nhưng phải ghi "không xem" vào phần giới hạn.

## Bảng trọng số theo loại project

| Chiều | Library/SDK | Service/App | Data/ML | Research | Infra | Docs/Process |
|---|:-:|:-:|:-:|:-:|:-:|:-:|
| D1 Artifact & version | ● | ○ | ● | ● | ● | ○ |
| D2 Build & reproducibility | ● | ● | ● | ● | ● | – |
| D3 Kiến trúc | ● | ● | ○ | ○ | ○ | – |
| D4 Interface & hợp đồng | ● | ● | ○ | ○ | ○ | – |
| D5 Tính đúng & test | ● | ● | ● | ● | ○ | – |
| D6 Control & độc lập | ○ | ○ | ● | ● | ○ | ○ |
| D7 Dữ liệu & provenance | ○ | ● | ● | ● | ○ | ○ |
| D8 Measurement & claim | – | ○ | ● | ● | – | ○ |
| D9 Bảo mật & license | ● | ● | ● | ○ | ● | ○ |
| D10 Reliability & vận hành | ○ | ● | ○ | ○ | ● | – |
| D11 Hiệu năng & chi phí | ○ | ● | ● | ○ | ○ | – |
| D12 Tài liệu & tri thức | ● | ○ | ○ | ● | ○ | ● |
| D13 Governance & quy trình | ○ | ○ | ○ | ● | ○ | ● |

---

## D1 — Artifact & version integrity
**Hỏi:** Artifact phát hành nào là chuẩn (canonical)? Cây làm việc có khớp commit/tag nào không? Có bản sao/archive lồng nào lệch nhau không?
**Tín hiệu đỏ:** working tree bẩn trong khi docs nói "đã chấp nhận"; archive trong repo thiếu module so với cây hiện tại; không có tag/release/manifest; version ghi ở nhiều nơi khác nhau; file DB/WAL/SHM bẩn lẫn trong commit nguồn.
**Evidence:** `git status --porcelain`, `git log -1`, so sánh danh sách file archive với thư mục (script làm sẵn), hash manifest.

## D2 — Build, packaging, reproducibility
**Hỏi:** Cài và chạy từ clean checkout chỉ bằng metadata có sẵn được không? Phụ thuộc có khai báo và ghim phiên bản không? Có CI chạy trên môi trường sạch không?
**Tín hiệu đỏ:** manifest rỗng (0 byte) hoặc thiếu; test dựa vào đường dẫn tuyệt đối của máy tác giả; phải đặt `PYTHONPATH` bằng tay mới import được; không có lockfile; không có CI; lệnh build chỉ có trong đầu người viết.
**Evidence:** thử cài trong venv/thư mục tạm (Pha 4), script (manifest rỗng, hard-code path), danh sách lệnh trong README so với thực tế chạy.

## D3 — Kiến trúc & ranh giới
**Hỏi:** Ranh giới system có khớp đồ thị phụ thuộc không? Có entry point chuẩn không? Có hai cơ chế làm cùng một việc không?
**Tín hiệu đỏ:** nhiều runner/registry song song; module "thần" fan-in/fan-out cao; phụ thuộc vòng; lớp thấp import lớp cao; code chết; logic nghiệp vụ nằm trong script thí nghiệm.
**Evidence:** đồ thị import thô, số dòng theo module, `grep` tên registry, so sánh CLI với API.

## D4 — Interface & hợp đồng
**Hỏi:** API công khai là gì? Dispatcher có làm đúng điều tên nó hứa? Schema dữ liệu xuyên lifecycle có được định nghĩa/validate/version?
**Tín hiệu đỏ:** tên ngụ ý nhiều hơn hành vi (xem `02` mục 9); payload là dict tự do; thay đổi schema không có test hợp đồng; CLI chỉ phơi bày một phần registry mà không tài liệu hoá.
**Evidence:** đọc dispatcher, chạy thử mục registry đầu-cuối, đối chiếu tài liệu.

## D5 — Tính đúng & chất lượng test
**Hỏi:** Test chạy được bằng lệnh chính thức không? Chúng kiểm tra điều gì (đơn vị, hợp đồng, tích hợp, đầu-cuối, backend thật)? Test skip vì lý do gì? Có test nào không thể thất bại?
**Tín hiệu đỏ:** lỗi collection bị đọc nhầm thành lỗi logic (hoặc ngược lại); skip lớn không giải thích; mock/fake bao phủ toàn bộ đường tích hợp; fixture phụ thuộc máy; assertion yếu (chỉ kiểm tra "không ném lỗi"); không có test cho đường lỗi.
**Evidence:** kết quả chạy có phạm vi (xem `04`), danh sách skip + lý do, mẫu đọc test, độ phủ nếu đo được. Test dùng backend giả chỉ chứng minh harness (engineering evidence).

## D6 — Cưỡng chế control & tính độc lập
**Hỏi:** Với mỗi cơ chế an toàn/chất lượng (tách vai người viết–người kiểm, quality guard, kiểm tra chống sửa, giới hạn quyền), nó (a) có không, (b) bật mặc định/cưỡng chế không, (c) có bằng chứng từng chạy không?
**Tín hiệu đỏ:** "độc lập" chỉ là nhãn do người gọi tự khai; có đường fallback âm thầm về cùng một actor; cảnh báo log thay vì fail-fast ở chế độ cần độ tin cậy; guard hợp lệ chỉ khi người dùng truyền đủ tham số.
**Evidence:** đọc đường mặc định của code, chạy cấu hình tối thiểu, tìm `fallback`/`default`/`or <khác>`.

## D7 — Dữ liệu, state, provenance
**Hỏi:** Lần theo được một kết quả về input, cấu hình, mã nguồn và actor tạo ra nó không? State lưu thế nào, có replay/idempotent không? Cơ chế chống sửa (hash chain, seal) bảo vệ điều gì và không bảo vệ điều gì?
**Tín hiệu đỏ:** nhiều quy ước state khác nhau; định danh không thống nhất giữa các runner; tamper-evident bị gọi là tamper-proof; dữ liệu cá nhân trong repo; DB commit lẫn mã nguồn.
**Evidence:** schema file kết quả/ledger, thử truy vết một run từ đầu đến cuối.

## D8 — Measurement & claim validity
Chiều cho project nào đưa ra khẳng định về chất lượng/hiệu quả (ML, nghiên cứu, benchmark, A/B).
**Hỏi:** Khẳng định là gì? Endpoint chính là gì và đã chốt trước chưa? Có baseline công bằng (cùng ngân sách) không? Người/mô hình chấm có độc lập, mù, đủ số lượng, có đo đồng thuận không? Metric là proxy hay đo thẳng? Có rò rỉ dữ liệu/tune trên tập đánh giá không? Mô hình chấm có thiên vị chính nó không?
**Tín hiệu đỏ:** kết quả chủ yếu từ backend giả hoặc smoke test nhưng được đọc như hiệu quả thật; metric proxy gộp thành verdict; ceiling/phân loại "other" chưa được kiểm; tune trên chính tập dùng để kết luận; không có khoảng tin cậy/quy tắc quyết định; so sánh chi phí lệch (ví dụ gấp 5 lần số prompt) mà không báo.
**Evidence:** protocol/preregistration, báo cáo kết quả, bảng claim–evidence. Dùng nhãn: *engineering pass*, *exploratory*, *confirmatory*.

## D9 — Bảo mật, quyền riêng tư, license, phụ thuộc
**Hỏi:** Có secret/token trong repo hoặc lịch sử không? Phụ thuộc có nguồn tin cậy, được ghim, có lỗ hổng đã biết không? Dữ liệu cá nhân được xử lý/ lưu thế nào? License của project và của phụ thuộc có tương thích không? Đầu vào không tin cậy đi vào đâu (injection, deserialize không an toàn, đường dẫn)?
**Tín hiệu đỏ:** script báo dấu hiệu secret; file `.env`/key được track; DB có dữ liệu thật trong repo; không có LICENSE; thực thi/eval chuỗi từ nguồn ngoài; quyền file quá rộng.
**Evidence:** kết quả script (che giá trị), `git log -S` tìm secret trong lịch sử nếu được phép, danh sách phụ thuộc. Nếu không có mạng thì không tra CVE được: ghi `UNKNOWN` và nêu lệnh quét nên chạy sau.

## D10 — Độ tin cậy & vận hành
**Hỏi:** Lỗi được xử lý thế nào (retry, timeout, idempotency, partial failure)? Có quan sát được hệ thống (log có cấu trúc, metric, trace)? Có rollback/phục hồi? Xử lý đồng thời có an toàn không (khoá file, race trên file state)?
**Tín hiệu đỏ:** `except: pass`; không timeout; state file ghi không nguyên tử; không có đường rollback; chỉ chạy thủ công; cron/job không có cảnh báo.
**Evidence:** đọc đường lỗi, tìm `except`/`retry`/`timeout`, thử cố ý làm lỗi nhỏ trong môi trường tạm nếu cho phép.

## D11 — Hiệu năng & chi phí
**Hỏi:** Chi phí trên mỗi đơn vị kết quả (prompt/token/giây CPU/đô la) là bao nhiêu và có đo không? Điểm nóng ở đâu? Có phình theo kích thước đầu vào không?
**Tín hiệu đỏ:** không đo chi phí; chi phí giữa các biến thể khác nhau nhiều lần mà báo cáo không nêu; vòng lặp O(n²) trên dữ liệu lớn dần.
**Evidence:** số liệu chi phí có sẵn trong kết quả, đo thô bằng thời gian/đếm lời gọi.

## D12 — Tài liệu & tri thức
**Hỏi:** README có phản ánh đúng hiện trạng không? Có một nguồn sự thật cho kiến trúc và quyết định không? Người mới có dựng và chạy được trong một giờ không?
**Tín hiệu đỏ:** số test/phiên bản trong tài liệu lệch với thực tế; nhiều tài liệu kế hoạch cùng tồn tại; tri thức nằm ở nhiều kênh (file, DB, lịch sử git) không rõ cái nào chuẩn; tài liệu không ghi ngày/phiên bản mà nó mô tả.
**Evidence:** đối chiếu từng con số/lệnh trong README với thực tế; ghi tuổi tài liệu.

## D13 — Governance & quy trình
**Hỏi:** Ai được thay đổi cái gì, ai xác nhận? Người xác nhận có độc lập với người làm không? Thay đổi có liên kết tới bằng chứng (test, evidence, spec) không? Có tiêu chí chấp nhận trước khi làm?
**Tín hiệu đỏ:** người làm tự xác nhận; spec không có tiêu chí chấp nhận/falsifier; kết luận trong báo cáo không trỏ tới commit/run; quy trình mô tả đẹp nhưng lịch sử git không thể hiện việc tuân thủ.
**Evidence:** tài liệu quy trình, lịch sử commit/PR/review, mẫu vài thay đổi để kiểm tra quy trình có được tuân theo không.
