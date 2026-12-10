# Audit Project Skill

Skill audit toàn diện một project/repo bất kỳ (phần mềm, data/ML, nghiên cứu, hạ tầng, tài liệu): phân tích nguyên nhân gốc (RCA) và lập roadmap theo thứ tự phụ thuộc, kèm verdict sẵn sàng (readiness).

Mỗi kết luận trong báo cáo đều gắn với bằng chứng kiểm tra lại được, mỗi vấn đề truy tới nguyên nhân gốc, và mỗi bước sửa có lý do thứ tự rõ ràng.

## Cấu trúc repo

```
├── project-audit/
│   ├── SKILL.md              # Hướng dẫn chính của skill (7 pha audit)
│   ├── README.md             # Mô tả ngắn gói skill
│   ├── references/           # Tài liệu chuyên sâu cho từng pha
│   │   ├── 01-scope-and-inventory.md
│   │   ├── 02-system-lifecycle-mapping.md
│   │   ├── 03-audit-dimensions.md
│   │   ├── 04-verification-protocol.md
│   │   ├── 05-rca-method.md
│   │   ├── 06-severity-and-readiness.md
│   │   ├── 07-report-template.md
│   │   ├── 08-self-check.md
│   │   └── 09-worked-examples.md
│   └── scripts/
│       └── audit_inventory.py  # Kiểm kê chỉ-đọc (Phase 1)
└── LICENSE
```

## Cài đặt như một skill

Copy thư mục `project-audit/` vào thư mục skills của agent bạn dùng, ví dụ:

```bash
# Claude Code
cp -r project-audit ~/.claude/skills/

# Các agent hỗ trợ chuẩn Agent Skills khác
cp -r project-audit .agents/skills/
```

Skill tự kích hoạt khi bạn yêu cầu audit, rà soát, đánh giá project/repo, RCA, due diligence kỹ thuật...

## Quy trình 7 pha

| Pha | Nội dung |
|---|---|
| 0 | Chốt phạm vi và hợp đồng audit |
| 1 | Kiểm kê (inventory) — chạy `audit_inventory.py` |
| 2 | Bản đồ system / lifecycle / interface / vòng phản hồi |
| 3 | Thăm dò theo 13 chiều audit |
| 4 | Kiểm chứng bằng chạy thật, ma trận claim–evidence |
| 5 | Finding và RCA (contain / fix / prevent / detect) |
| 6 | Mức độ P0–P3, verdict readiness, roadmap dạng gate |
| 7 | Tự kiểm và giao báo cáo |

Độ sâu chọn được: **Quick**, **Standard** (mặc định), **Deep**.

## Script kiểm kê

Chỉ-đọc, chỉ dùng thư viện chuẩn, không cần mạng:

```bash
python3 project-audit/scripts/audit_inventory.py /đường/dẫn/project
python3 project-audit/scripts/audit_inventory.py /đường/dẫn/project --json
```

Script thu thập bằng chứng cứng trong một lần: số file/LOC, manifest rỗng, trạng thái git, archive lồng nhau, file trùng tên khác nội dung, đường dẫn tuyệt đối hard-code, dấu hiệu secret, test bị skip, entry point.

## Đầu ra mặc định

- `<TÊN_PROJECT>_AUDIT_RCA.md` theo template báo cáo
- Evidence ledger (mỗi finding trỏ tới evidence ID)
- Sơ đồ Mermaid: system map, từng lifecycle, đồ thị tổng
- Tóm tắt điều hành trong một trang + verdict readiness

## Khi nào nên dùng

- "Project này có ổn không?", "Sẵn sàng release chưa?"
- Technical due diligence trước khi nhận bàn giao
- Tìm nguyên nhân gốc vì sao project khó tái lập / lộn xộn
- Audit lại chính một báo cáo audit có sẵn

Không dùng cho review một PR/diff nhỏ hay debug một lỗi đơn lẻ.

## License

[MIT](LICENSE)
