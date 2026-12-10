# Audit Project Skill

A comprehensive audit skill for any project/repo (software, data/ML, research, infrastructure, documentation): root cause analysis (RCA) and a dependency-ordered roadmap, with a readiness verdict.

Every conclusion in the report is tied to re-checkable evidence, every issue is traced to its root cause, and every remediation step has a clear ordering rationale.

## Repository structure

```
├── project-audit/
│   ├── SKILL.md              # Main skill guide (7 audit phases)
│   ├── README.md             # Short package description (Vietnamese)
│   ├── references/           # In-depth docs for each phase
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
│       └── audit_inventory.py  # Read-only inventory (Phase 1)
├── README.md                 # This file (English)
├── README-vi.md              # Vietnamese version
└── LICENSE
```

## Install as a skill

Copy the `project-audit/` folder into your agent's skills directory, for example:

```bash
# Claude Code
cp -r project-audit ~/.claude/skills/

# Other agents supporting the Agent Skills standard
cp -r project-audit .agents/skills/
```

The skill triggers when you ask for an audit, review, project/repo assessment, RCA, technical due diligence...

## The 7-phase workflow

| Phase | Content |
|---|---|
| 0 | Fix the scope and audit contract |
| 1 | Inventory — run `audit_inventory.py` |
| 2 | System / lifecycle / interface / feedback-loop map |
| 3 | Probe along 13 audit dimensions |
| 4 | Verify by actually running things, claim–evidence matrix |
| 5 | Findings and RCA (contain / fix / prevent / detect) |
| 6 | Severity P0–P3, readiness verdict, gate-based roadmap |
| 7 | Self-check and deliver the report |

Available depths: **Quick**, **Standard** (default), **Deep**.

## Inventory script

Read-only, standard library only, no network needed:

```bash
python3 project-audit/scripts/audit_inventory.py /path/to/project
python3 project-audit/scripts/audit_inventory.py /path/to/project --json
```

The script collects hard evidence in one pass: file/LOC counts, empty manifests, git state, nested archives, same-name files with different content, hard-coded absolute paths, secret hints, skipped tests, entry points.

## Default outputs

- `<PROJECT_NAME>_AUDIT_RCA.md` following the report template
- Evidence ledger (every finding points to an evidence ID)
- Mermaid diagrams: system map, each lifecycle, overall graph
- One-page executive summary + readiness verdict

## When to use it

- "Is this project healthy?", "Is it ready to release?"
- Technical due diligence before taking over a codebase
- Root-cause hunting for why a project is hard to reproduce / messy
- Auditing an existing audit report

Not for reviewing a single small PR/diff or debugging one isolated bug.

## License

[MIT](LICENSE)
