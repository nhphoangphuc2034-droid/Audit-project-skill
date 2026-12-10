# 02 — Bản đồ system, lifecycle, interface và vòng khép kín (Pha 2)

## Mục lục
1. Định nghĩa và quy tắc đếm "system"
2. Plane: nhóm system theo vai trò
3. Kiểm tra ranh giới bằng đồ thị phụ thuộc
4. Lifecycle: định nghĩa, quy tắc đếm, bản ghi
5. Ma trận system × lifecycle
6. Bảng interface xuyên lifecycle
7. Vòng khép kín và chuỗi bằng chứng (chain-of-evidence)
8. Quy tắc vẽ Mermaid
9. Kiểm tra hợp đồng registry/dispatcher/API
10. Thành phần hỗ trợ và lịch sử

---

## 1. Định nghĩa và quy tắc đếm "system"

**System (logical)** là một ranh giới trách nhiệm thoả cả ba điều kiện:
1. có **đầu vào/đầu ra** nhận diện được;
2. có **hợp đồng dữ liệu** (kiểu/schema/giao thức) với phần còn lại;
3. đưa ra **quyết định riêng** (chọn, lọc, biến đổi, cưỡng chế) mà phần khác không làm thay.

Nó không có nghĩa là microservice hay tiến trình triển khai riêng. Trong một monorepo, một system có thể là vài module cùng một thư mục.

Phép thử nhanh: *nếu thay hoàn toàn phần này bằng một bản khác tôn trọng cùng hợp đồng, phần còn lại có cần đổi không?* Nếu không cần, đó là một system. Nếu đổi một thứ mà hàng xóm cũng phải đổi theo hợp đồng, có lẽ chúng là cùng một system.

**Không đếm thành system** (và phải ghi vì sao không đếm):
- cấu hình/biến thể/tham số hoá (ví dụ 12 "profile" chỉ là cấu hình của một system sinh nội dung);
- phần tử của registry/bảng dispatch;
- helper/tiện ích dùng chung không có quyết định riêng;
- snapshot lịch sử, bản vendored, thư mục `legacy/`;
- artifact sinh ra (report, build output, cache);
- dữ liệu/DB bổ trợ không nằm trên đường chạy.

**Quy tắc đếm phải viết ra trước khi đếm.** Nếu số kết quả "tròn đẹp" (ví dụ số system bằng đúng số lifecycle), hãy tự hỏi có phải đã tách/gộp cho khớp không, rồi kiểm lại bằng đồ thị phụ thuộc (mục 3).

Bản ghi mỗi system:

| Trường | Nội dung |
|---|---|
| ID, tên | S1... |
| Plane | runtime / vận hành / đánh giá / quản trị... |
| Trách nhiệm | 1–2 câu |
| Điểm vào | hàm/CLI/API chính |
| Đầu ra / kiểu dữ liệu | |
| Thành phần nguồn | module/thư mục |
| Ranh giới | cái gì *không* thuộc nó, nó phụ thuộc ai |
| Giới hạn & hiểu nhầm hay gặp | ví dụ "cơ chế X là tuỳ chọn, không phải mặc định" |
| Evidence | E-xxx |

## 2. Plane: nhóm system theo vai trò

Đừng trộn các loại system khác bản chất vào một danh sách phẳng mà không gắn nhãn. Gắn mỗi system vào một plane:

- **Runtime plane** — thứ chạy khi người dùng dùng sản phẩm.
- **Operations/Experiment plane** — chạy hàng loạt, đóng băng cấu hình, quản lý state, replay.
- **Evaluation/Evidence plane** — đo, chấm, kiểm tra giả thuyết, tạo bằng chứng.
- **Governance/Knowledge plane** — quy trình thay đổi, review, tri thức dự án, phiên bản/phát hành.

Một project phần mềm thuần có thể chỉ có runtime + governance; project nghiên cứu thường đủ bốn. Plane giúp thấy ngay system nào *không nằm trên đường chạy* (governance) nhưng vẫn quyết định chất lượng của phần còn lại.

## 3. Kiểm tra ranh giới bằng đồ thị phụ thuộc

Ranh giới "do người audit khẳng định" dễ sai. Kiểm tra bằng dữ liệu:

- Dựng đồ thị import thô (grep `import`/`require`/`use`) giữa các module; nhóm theo system đề xuất.
- Tìm **phụ thuộc vòng**, module có **fan-in cao** (mọi nơi dùng) hoặc **fan-out cao** (biết quá nhiều), và nhập khẩu "ngược chiều" (lớp thấp import lớp cao).
- Nếu hai "system" import chéo nhau nhiều, xem lại ranh giới. Nếu một module cắt ngang nhiều system, ghi nó là thành phần dùng chung hoặc finding.
- Ghi phương pháp (lệnh grep/công cụ) vào evidence để người khác chạy lại.

## 4. Lifecycle

**Lifecycle** là chuỗi trạng thái của *một thực thể xác định* từ lúc được kích hoạt đến lúc kết thúc: một request, một run thí nghiệm, một artifact phát hành, một thay đổi code, một bản ghi dữ liệu, một tài liệu.

Quy tắc đếm (viết ra trước):
- Mỗi lifecycle có **thực thể chính + trigger + trạng thái kết thúc** riêng.
- Biến thể do tham số/cấu hình không phải lifecycle mới; đường chạy khác về *thực thể, bước hoặc trạng thái kết thúc* mới là lifecycle mới.
- Lifecycle không nhất thiết ánh xạ 1–1 với system. Nhiều lifecycle runtime có thể cùng đi qua vài system; có lifecycle chỉ ở plane quản trị.

Bản ghi mỗi lifecycle:

```markdown
## L<n> — <tên> (`entrypoint()`)
**Mục tiêu:** ...
**Thực thể & trigger:** ...
**Các bước:** (đánh số, mỗi bước ghi system S-ref thực thi)
**Control point:** nơi kiểm tra/cưỡng chế/ghi nhận
**State lưu ở đâu:** file/DB/bộ nhớ; có idempotent/replay không
**Thất bại, retry, rollback:** ...
**Điểm quan sát:** log, ledger, metric
**Khoảng trống:** ...
**Evidence:** E-xxx
```
Kèm một graph Mermaid (mục 8).

## 5. Ma trận system × lifecycle

Một bảng nhỏ cho biết lifecycle nào đi qua system nào (●), để người đọc thấy ngay tính ghép nối và để phát hiện system "mồ côi" (không lifecycle nào dùng) hoặc lifecycle thiếu control.

| | L1 | L2 | L3 | L4 |
|---|:-:|:-:|:-:|:-:|
| S1 | ● | ● | | |
| S2 | | ● | ● | ● |

## 6. Bảng interface xuyên lifecycle

| Từ | Sang | Payload / hợp đồng | Có version? | Có validate? | Chế độ lỗi |
|---|---|---|---|---|---|
| L1–L4 | L5 | `Result`, ledger | ? | ? | ? |

Với mỗi interface hỏi bốn điều: schema ở đâu? ai sở hữu? thay đổi thế nào được phát hiện? sai thì thất bại to (fail-closed) hay âm thầm (fail-open)?

## 7. Vòng khép kín và chuỗi bằng chứng

Tìm các **vòng phản hồi** của project, ví dụ: runtime (tạo → kiểm → chọn), nghiên cứu (chạy → đo → kết luận), phát triển (RCA → spec → code → test → phát hành → chạy tiếp). Với mỗi vòng, kiểm tra **định danh nối** đi xuyên vòng: `run_id`, `task_id`, `commit SHA`, `config/protocol hash`, `evidence ID`, `artifact hash`.

Nếu các vòng không nối với nhau bằng định danh thống nhất thì dự án có "nhiều pipeline chạy được" nhưng không thể trả lời *thay đổi nào tạo ra kết quả nào*. Đây thường là rủi ro kiến trúc ở cấp project và nên thành finding riêng.

## 8. Quy tắc vẽ Mermaid

- Một flowchart cho mỗi lifecycle; tối đa khoảng 15 node. Dài hơn thì tách graph con.
- Dùng node quyết định (`{...}`) cho mọi rẽ nhánh; ghi nhãn trên cạnh (`-- Yes -->`).
- Đồ thị tổng: dùng `subgraph` theo plane; cạnh data-flow là mũi tên liền, cạnh phản hồi/thay đổi là mũi tên đứt (`-.->`) hoặc `linkStyle`.
- **Nếu văn bản nói "phân biệt bằng màu", code phải có `classDef`/`class`/`linkStyle` tương ứng.** Văn bản và diagram phải khớp nhau.
- Mỗi node có nhãn ngắn, trùng tên với hàm/thành phần thật. Tránh ký tự đặc biệt chưa được trích dẫn trong nhãn.
- Kiểm tra cú pháp trước khi giao (render thử hoặc dùng bộ phân tích Mermaid nếu có).

Khung đồ thị tổng có style:
```mermaid
flowchart TD
    classDef data fill:#e8f1ff,stroke:#2b6cb0;
    classDef feedback fill:#fff4e5,stroke:#c05621,stroke-dasharray:4 3;
    subgraph RT[Runtime plane]
        A[S1 generate]:::data --> B[S2 transform]:::data
    end
    subgraph EV[Evidence plane]
        C[S6 evaluate]:::data
    end
    B --> C
    C -. RCA / SPEC .-> A
```

## 9. Kiểm tra hợp đồng registry/dispatcher/API

Lỗi tích hợp hay gặp: **tên ngụ ý hành vi lớn hơn hành vi thật.** Quy trình:

1. Liệt kê mọi registry/bảng dispatch (tên → hàm) và mọi "facade".
2. Với mỗi mục, đọc dispatcher: nó gọi chuỗi nào? nhận input gì?
3. So với tên/tài liệu: tên có hứa nhiều hơn không (ví dụ mục `full_pipeline` nghe như chạy trọn chuỗi nhưng dispatcher chỉ gọi bước phân tích với input đã dựng sẵn)?
4. Kiểm tra song song: hai registry/hai runner làm việc gần giống nhau? CLI có phơi bày đủ mục không?
5. Nếu lệch: finding hợp đồng API, khuyến nghị gồm đổi tên, nối dispatcher, hoặc ghi rõ input contract + thêm contract test toàn chuỗi.

## 10. Thành phần hỗ trợ và lịch sử

Cuối phần bản đồ luôn có mục **"Không đếm thành system"** liệt kê: snapshot lịch sử, DB bổ trợ, archive lồng, tài liệu sinh ra — mỗi mục một dòng kèm lý do. Với archive lồng nhau, so sánh danh sách module với cây hiện tại; nếu archive thiếu module thì nó *không tương đương* cây hiện tại và cần được phân loại lịch sử hay artifact phát hành (nếu là artifact phát hành thì đã stale).
