# project-audit

Skill audit toàn diện project/repo + RCA + roadmap theo thứ tự phụ thuộc, kèm verdict readiness.

## Nội dung gói

| File | Vai trò |
|---|---|
| `SKILL.md` | Hướng dẫn chính: nguyên tắc cốt lõi, 7 pha, đầu ra, bẫy thường gặp |
| `references/01-scope-and-inventory.md` | Pha 0–1: chốt phạm vi, kiểm kê, mở evidence ledger |
| `references/02-system-lifecycle-mapping.md` | Pha 2: quy tắc đếm system/lifecycle, graph, interface |
| `references/03-audit-dimensions.md` | Pha 3: 13 chiều audit + trọng số theo loại project |
| `references/04-verification-protocol.md` | Pha 4: chạy build/test, ma trận claim–evidence |
| `references/05-rca-method.md` | Pha 5: schema finding, RCA 3 tầng, cụm nguyên nhân |
| `references/06-severity-and-readiness.md` | Pha 6: rubric P0–P3, readiness, gate roadmap |
| `references/07-report-template.md` | Pha 7: template báo cáo đầy đủ |
| `references/08-self-check.md` | Pha 7: danh sách tự kiểm trước khi giao |
| `references/09-worked-examples.md` | Ví dụ minh hoạ / audit lại báo cáo audit |
| `scripts/audit_inventory.py` | Pha 1: kiểm kê chỉ-đọc, in markdown hoặc `--json` |

## Cài đặt

Copy thư mục này vào thư mục skills của agent:

```bash
cp -r project-audit ~/.claude/skills/        # Claude Code
cp -r project-audit .agents/skills/          # agent hỗ trợ chuẩn Agent Skills
```

## Kiểm kê nhanh

```bash
python3 scripts/audit_inventory.py /đường/dẫn/project [--json] [--max-list 15]
```

Script chỉ-đọc, dùng thư viện chuẩn, không cần mạng.

## Đóng gói lại thành `.skill`

`.skill` chỉ là file zip của thư mục này:

```bash
# từ thư mục gốc của repo
zip -r project-audit.skill project-audit
```

Xem README gốc của repo để biết thêm chi tiết.
