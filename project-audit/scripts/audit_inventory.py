#!/usr/bin/env python3
"""audit_inventory.py — kiểm kê nhanh, chỉ-đọc (read-only) cho một project/repo.

Mục đích: lấy các "bằng chứng cứng" mà audit nào cũng cần ở Phase 1 (kiểm kê),
để không phải gõ tay hàng chục lệnh. Chỉ dùng thư viện chuẩn, không cần mạng.

Dùng:
    python3 audit_inventory.py <thư_mục_project> [--json] [--max-list 15]

Script KHÔNG sửa file nào trong project. Mọi kết quả là tín hiệu (signal) để
điều tra tiếp — không phải kết luận. Mỗi dòng có đường dẫn[:dòng] để đưa vào
evidence ledger.
"""
import argparse, collections, hashlib, json, os, re, subprocess, sys, tarfile, zipfile

SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", "env", ".tox",
             ".mypy_cache", ".pytest_cache", ".ruff_cache", "dist", "build", ".idea",
             ".vscode", ".next", "target", ".gradle", ".cache", "site-packages"}
CODE_EXT = {".py", ".js", ".jsx", ".ts", ".tsx", ".go", ".rs", ".java", ".kt", ".c", ".cc",
            ".cpp", ".h", ".hpp", ".cs", ".rb", ".php", ".swift", ".sh", ".lua", ".r", ".jl",
            ".scala", ".sql"}
CONFIG_EXT = {".json", ".yaml", ".yml", ".toml", ".ini", ".cfg", ".env", ".conf", ".gradle"}
ARCHIVE_EXT = (".zip", ".tar", ".tar.gz", ".tgz", ".tar.bz2", ".tar.xz", ".whl", ".jar", ".skill")
BIN_DB_EXT = {".db", ".sqlite", ".sqlite3", ".db-wal", ".db-shm", ".pyc", ".so", ".dll", ".exe",
              ".bin", ".pkl", ".pt", ".onnx", ".h5", ".npy", ".parquet"}
MANIFESTS = ["pyproject.toml", "setup.py", "setup.cfg", "requirements.txt", "Pipfile",
             "package.json", "go.mod", "Cargo.toml", "pom.xml", "build.gradle", "Gemfile",
             "composer.json", "environment.yml"]
LOCKFILES = ["poetry.lock", "uv.lock", "Pipfile.lock", "package-lock.json", "yarn.lock",
             "pnpm-lock.yaml", "Cargo.lock", "go.sum", "Gemfile.lock", "composer.lock"]
CI_HINTS = [".github/workflows", ".gitlab-ci.yml", "Jenkinsfile", "azure-pipelines.yml",
            ".circleci", "bitbucket-pipelines.yml", ".travis.yml"]
META_FILES = ["README.md", "README.rst", "README", "LICENSE", "LICENSE.md", "CHANGELOG.md",
              "CONTRIBUTING.md", "SECURITY.md", "ARCHITECTURE.md", ".gitignore", "Makefile",
              "Taskfile.yml", "justfile", "Dockerfile", "docker-compose.yml"]
ABS_PATH_RE = re.compile(r"(/storage/emulated/\S+|/home/[A-Za-z0-9_.-]+/\S+|/Users/[A-Za-z0-9_.-]+/\S+|"
                         r"[A-Za-z]:\\\\?[A-Za-z0-9_.\\\\ -]+|/mnt/\S+|/sdcard/\S+)")
SECRET_RES = [("aws_access_key", re.compile(r"AKIA[0-9A-Z]{16}")),
              ("private_key_block", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----")),
              ("github_token", re.compile(r"gh[pousr]_[A-Za-z0-9]{30,}")),
              ("api_key_like", re.compile(r"\bsk-[A-Za-z0-9]{20,}")),
              ("assign_secret", re.compile(r"(?i)(api[_-]?key|secret|token|passwd|password)\s*[:=]\s*['\"][^'\"\s]{8,}['\"]"))]
MARKER_RE = re.compile(r"\b(TODO|FIXME|HACK|XXX)\b")
SKIP_TEST_RE = re.compile(r"(@unittest\.skip|pytest\.mark\.skip|pytest\.skip\(|\.skipTest\(|\bxit\(|\bit\.skip\(|\btest\.skip\(|@Ignore)")
GENERIC_NAMES = {"__init__.py", "conftest.py", "setup.py", "index.js", "index.ts", "main.py",
                 "__main__.py", "utils.py", "config.py", "types.ts", "mod.rs"}


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_lines(path, limit=2_000_000):
    try:
        if os.path.getsize(path) > limit:
            return []
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            return f.read().splitlines()
    except OSError:
        return []


def git(root, *args):
    try:
        r = subprocess.run(["git", "-C", root, *args], capture_output=True, text=True, timeout=30)
        return r.stdout.strip() if r.returncode == 0 else None
    except Exception:
        return None


def archive_names(path):
    try:
        if path.endswith((".zip", ".whl", ".jar", ".skill")):
            with zipfile.ZipFile(path) as z:
                return [n for n in z.namelist() if not n.endswith("/")]
        with tarfile.open(path) as t:
            return [m.name for m in t.getmembers() if m.isfile()]
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--max-list", type=int, default=15)
    a = ap.parse_args()
    root, N = os.path.abspath(a.root), a.max_list
    if not os.path.isdir(root):
        sys.exit(f"Không phải thư mục: {root}")

    files, skipped_dirs, dir_names = [], collections.Counter(), set()
    for d, dirs, fs in os.walk(root):
        dir_names.update(dirs)
        for x in list(dirs):
            if x in SKIP_DIRS:
                skipped_dirs[x] += 1
                dirs.remove(x)
        for f in fs:
            p = os.path.join(d, f)
            if os.path.islink(p):
                continue
            files.append(p)
    rel = lambda p: os.path.relpath(p, root)
    ext_of = lambda p: (os.path.splitext(p)[1].lower() if not p.lower().endswith((".tar.gz", ".tar.bz2", ".tar.xz")) else ".tar" + os.path.splitext(p)[1].lower())

    R = {"root": root, "file_count": len(files), "skipped_dirs": dict(skipped_dirs)}

    by_ext, loc = collections.Counter(), collections.Counter()
    for p in files:
        e = ext_of(p)
        by_ext[e or "(none)"] += 1
        if e in CODE_EXT:
            loc[e] += len(read_lines(p))
    R["files_by_ext"] = dict(by_ext.most_common(15))
    R["loc_by_ext"] = dict(loc.most_common(10))

    sizes = sorted(((os.path.getsize(p), rel(p)) for p in files), reverse=True)
    R["largest_files"] = [{"bytes": s, "path": r} for s, r in sizes[:10]]

    base = {os.path.basename(p) for p in files}
    zero = [rel(p) for p in files if os.path.getsize(p) == 0]
    key_zero = [z for z in zero if os.path.basename(z) in set(MANIFESTS + META_FILES + LOCKFILES)]
    R["zero_byte_files"] = {"total": len(zero), "key_files": key_zero, "sample": zero[:N]}

    R["presence"] = {
        "manifests": [m for m in MANIFESTS if m in base],
        "lockfiles": [m for m in LOCKFILES if m in base],
        "ci": [c for c in CI_HINTS if os.path.exists(os.path.join(root, c))],
        "meta": [m for m in META_FILES if m in base],
        "has_tests_dir": bool(dir_names & {"tests", "test", "spec", "__tests__"}),
    }

    # git
    g = {"is_repo": os.path.isdir(os.path.join(root, ".git")) or git(root, "rev-parse", "--is-inside-work-tree") == "true"}
    if g["is_repo"]:
        g["head"] = git(root, "log", "-1", "--format=%h %s")
        g["branch"] = git(root, "rev-parse", "--abbrev-ref", "HEAD")
        st = git(root, "status", "--porcelain") or ""
        lines = [l for l in st.splitlines() if l.strip()]
        g["dirty_entries"] = len(lines)
        g["untracked"] = sum(1 for l in lines if l.startswith("??"))
        g["modified"] = sum(1 for l in lines if not l.startswith("??"))
        g["status_sample"] = lines[:N * 2]
        tracked = (git(root, "ls-files") or "").splitlines()
        g["tracked_binary_or_db"] = [t for t in tracked if ext_of(t) in BIN_DB_EXT][:N]
        g["tags"] = (git(root, "tag", "--list") or "").splitlines()[:10]
        g["commit_count"] = git(root, "rev-list", "--count", "HEAD")
    R["git"] = g

    # archives vs working tree
    arch = []
    for p in files:
        if p.lower().endswith(ARCHIVE_EXT):
            names = archive_names(p)
            item = {"path": rel(p), "bytes": os.path.getsize(p), "entries": None if names is None else len(names)}
            if names:
                stem = re.sub(r"(\.tar\.(gz|bz2|xz)|\.[A-Za-z]+)$", "", os.path.basename(p))
                sib = os.path.join(os.path.dirname(p), stem)
                if os.path.isdir(sib):
                    in_arch = {os.path.basename(n) for n in names if os.path.splitext(n)[1].lower() in CODE_EXT}
                    in_dir = {os.path.basename(x) for x in files if x.startswith(sib + os.sep) and os.path.splitext(x)[1].lower() in CODE_EXT}
                    item["sibling_dir"] = rel(sib)
                    item["code_files_only_in_dir"] = sorted(in_dir - in_arch)[:N]
                    item["code_files_only_in_archive"] = sorted(in_arch - in_dir)[:N]
                    item["stale_suspect"] = bool(in_dir - in_arch)
            arch.append(item)
    R["archives"] = arch

    # same basename, different hash
    groups = collections.defaultdict(list)
    for p in files:
        b = os.path.basename(p)
        if os.path.splitext(b)[1].lower() in CODE_EXT and b not in GENERIC_NAMES and os.path.getsize(p) < 3_000_000:
            groups[b].append(p)
    dups = []
    for b, ps in groups.items():
        if len(ps) > 1:
            hs = {sha(p) for p in ps}
            if len(hs) > 1:
                dups.append({"name": b, "copies": [rel(p) for p in ps][:5], "distinct_versions": len(hs)})
    R["same_name_diff_content"] = sorted(dups, key=lambda d: -d["distinct_versions"])[:N]

    # content scans
    abs_hits, sec_hits, markers, skips = [], [], collections.Counter(), collections.Counter()
    test_files = 0
    for p in files:
        e = ext_of(p)
        if e not in CODE_EXT and e not in CONFIG_EXT:
            continue
        is_test = bool(re.search(r"(^|[/\\])(tests?|spec|__tests__)[/\\]|test_|_test\.|\.test\.|\.spec\.", rel(p)))
        test_files += is_test and e in CODE_EXT
        for i, line in enumerate(read_lines(p), 1):
            if ABS_PATH_RE.search(line) and not line.lstrip().startswith(("#", "//")):
                m = ABS_PATH_RE.search(line).group(0).rstrip("\"',;)]}")
                abs_hits.append({"at": f"{rel(p)}:{i}", "match": m[:80], "in_test": is_test})
            for name, rx in SECRET_RES:
                if rx.search(line):
                    sec_hits.append({"at": f"{rel(p)}:{i}", "kind": name})
            if e in CODE_EXT:
                if MARKER_RE.search(line):
                    markers[rel(p)] += 1
                if SKIP_TEST_RE.search(line):
                    skips[rel(p)] += 1
    R["hardcoded_abs_paths"] = {"total": len(abs_hits), "in_tests": sum(h["in_test"] for h in abs_hits), "sample": abs_hits[:N]}
    R["secret_like"] = {"total": len(sec_hits), "sample": sec_hits[:N], "note": "giá trị đã bị che; xác minh thủ công, không dán secret vào report"}
    R["todo_markers"] = {"total": sum(markers.values()), "top_files": markers.most_common(5)}
    R["tests"] = {"test_code_files": test_files, "skip_markers_total": sum(skips.values()), "skip_top_files": skips.most_common(5)}

    # entry points (heuristic)
    entries = []
    for p in files:
        b = os.path.basename(p)
        if b == "__main__.py":
            entries.append(f"{rel(p)} (python -m)")
        elif b == "package.json":
            txt = "\n".join(read_lines(p))
            if '"scripts"' in txt or '"bin"' in txt:
                entries.append(f"{rel(p)} (scripts/bin)")
        elif b == "pyproject.toml" and "[project.scripts]" in "\n".join(read_lines(p)):
            entries.append(f"{rel(p)} ([project.scripts])")
        elif b == "Makefile":
            entries.append(f"{rel(p)} (make targets)")
    R["entry_point_hints"] = entries[:N]

    if a.json:
        print(json.dumps(R, ensure_ascii=False, indent=2))
        return
    out = []
    w = out.append
    w(f"# Inventory: {root}\n")
    w(f"- Số file: {R['file_count']} (bỏ qua thư mục: {', '.join(skipped_dirs) or 'không'})")
    w(f"- Theo đuôi: {R['files_by_ext']}")
    w(f"- LOC mã nguồn: {R['loc_by_ext']}")
    p = R["presence"]
    w(f"- Manifest: {p['manifests'] or 'KHÔNG CÓ'} | Lockfile: {p['lockfiles'] or 'không'} | CI: {p['ci'] or 'KHÔNG CÓ'}")
    w(f"- Meta: {p['meta']} | thư mục tests: {p['has_tests_dir']}")
    z = R["zero_byte_files"]
    w(f"- File 0 byte: {z['total']} (quan trọng: {z['key_files'] or 'không'})")
    w("\n## Git")
    if g["is_repo"]:
        w(f"- HEAD: {g['head']} | nhánh: {g['branch']} | commits: {g['commit_count']} | tags: {g['tags'] or 'không'}")
        w(f"- Working tree: {g['dirty_entries']} mục bẩn (modified {g['modified']}, untracked {g['untracked']})")
        for s in g["status_sample"]:
            w(f"    {s}")
        w(f"- Binary/DB được track: {g['tracked_binary_or_db'] or 'không'}")
    else:
        w("- Không phải git repo (không có HEAD để gắn kết quả audit vào → ghi hash thư mục/manifest thay thế)")
    w("\n## Archive trong cây")
    for it in arch or []:
        w(f"- {it['path']} ({it['entries']} entry)" + (f" | sibling `{it['sibling_dir']}` | chỉ có trong dir: {it['code_files_only_in_dir']} | STALE?={it['stale_suspect']}" if 'sibling_dir' in it else ""))
    if not arch:
        w("- không có")
    w("\n## File cùng tên, nội dung khác (nghi bản cũ/nhân bản)")
    for d in R["same_name_diff_content"] or []:
        w(f"- {d['name']}: {d['distinct_versions']} phiên bản — {d['copies']}")
    if not R["same_name_diff_content"]:
        w("- không có")
    ha = R["hardcoded_abs_paths"]
    w(f"\n## Đường dẫn tuyệt đối hard-code: {ha['total']} (trong test: {ha['in_tests']})")
    for h in ha["sample"]:
        w(f"- {h['at']} → {h['match']}")
    sc = R["secret_like"]
    w(f"\n## Dấu hiệu secret: {sc['total']} ({sc['note']})")
    for h in sc["sample"]:
        w(f"- {h['at']} [{h['kind']}]")
    w(f"\n## Test: {R['tests']['test_code_files']} file test | skip markers: {R['tests']['skip_markers_total']} {R['tests']['skip_top_files']}")
    w(f"## TODO/FIXME: {R['todo_markers']['total']} — top: {R['todo_markers']['top_files']}")
    w(f"## Gợi ý entry point: {R['entry_point_hints'] or 'không thấy — tự tìm'}")
    w("\n> Đây là tín hiệu để điều tra, không phải kết luận. Ghi từng dòng quan trọng vào evidence ledger.")
    print("\n".join(out))


if __name__ == "__main__":
    main()
