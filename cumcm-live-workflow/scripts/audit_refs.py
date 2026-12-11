"""引用体检：检查文档里指向的文件是否真实存在（死链），并扫凭证残留。

用法（在仓库根目录）：
    python cumcm-live-workflow/scripts/audit_refs.py

判定口径（可解释，宁少报不误报）：
  1. 只检查反引号里形如“文件/目录”的 token（带已知扩展名或以 / 结尾）；
  2. 跳过：命令（含空格）、占位符（含 < > { } $ * ~）、URL、通配、`-vX.Y` 版本号；
  3. 跳过历史叙述行：含“已清空 / 已删除 / 旧版 / 历史 / 安装目标”的行；
  4. 跳过安装目标目录（以 . 开头的隐藏目录）与题号目录（20xx 开头）；
  5. 允许运行期才生成的文件（FUTURE 白名单）；
  6. 解析：相对该 md 目录 → 仓库根 → 按 basename 全仓查找（文件与目录都索引）。
退出码：0 没问题，1 有死链。
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXTS = (".md", ".txt", ".tex", ".pdf", ".py", ".ps1", ".json", ".csv",
        ".docx", ".doc", ".xlsx", ".m", ".png", ".svg", ".zip", ".yaml", ".yml")
FUTURE = {"评审处置.md", "main_R1.pdf", "main.pdf", "main.tex", "_说明.md",
          ".mcm_env.json", "_pagecount.txt", "支撑材料.zip", "AI工具使用详情.pdf"}
HISTORY = ("已清空", "已删除", "旧版", "历史", "安装目标", "示例目录")
TOKEN = re.compile(r"`([^`\n]{2,160})`")
CRED = re.compile(r"ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}")


def build_index(root: Path):
    files, dirs, names = set(), set(), set()
    for p in root.rglob("*"):
        if ".git" in p.parts:
            continue
        rel = str(p.relative_to(root)).replace("\\", "/")
        if p.is_file():
            files.add(rel)
            names.add(p.name)
        else:
            dirs.add(rel)
            names.add(p.name)          # 目录名也入索引，便于裸名解析
    return files, dirs, names


def classify(tok: str):
    t = tok.strip().strip("()（）,.;，。")
    if " " in t or any(c in t for c in "<>{}*$~"):
        return "skip"
    if t.startswith(("http://", "https://")) or re.search(r"-vX\.Y", t):
        return "skip"
    if not (t.endswith(EXTS) or t.endswith("/")):
        return "skip"
    if Path(t.rstrip("/")).name in FUTURE:
        return "skip"
    if t.startswith(".") or re.match(r"^20\d\d", t):
        return "skip"
    if any(seg.startswith(".") for seg in t.split("/")):
        return "skip"                  # .claude/ .cursor/ 之类安装目标
    if any(k in t for k in ("题号", "PROJECT_ROOT", "SKILL_ROOT")):
        return "skip"                  # 项目内相对占位
    return "check"


def main() -> int:
    files, dirs, names = build_index(ROOT)
    TOP_NAMES = {p.name for p in ROOT.iterdir() if p.name != ".git"}
    TOP_NAMES |= {p.name for p in (ROOT / "cumcm-live-workflow").iterdir()}
    dead, cred, checked = [], [], 0
    for md in ROOT.rglob("*.md"):
        if ".git" in md.parts:
            continue
        rel_dir = str(md.parent.relative_to(ROOT)).replace("\\", "/")
        for line in md.read_text(encoding="utf-8", errors="replace").splitlines():
            if any(h in line for h in HISTORY):
                continue
            for tok in TOKEN.findall(line):
                if classify(tok) != "check":
                    continue
                t = tok.strip().rstrip("/")
                first = t.split("/")[0]
                if first not in TOP_NAMES:
                    continue          # 首段不是仓库里的真实顶层名（.claude / ~ / 外链目录），跳过
                checked += 1
                cands = {f"{rel_dir}/{t}".lstrip("./"), t}
                ok = (any(c in files for c in cands)
                      or any(c in dirs for c in cands)
                      or Path(t).name in names)
                if not ok:
                    dead.append((str(md.relative_to(ROOT)), tok.strip()))
        for i, line2 in enumerate(md.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            if CRED.search(line2):
                cred.append((str(md.relative_to(ROOT)), i))

    print(f"== 引用体检（{ROOT.name}）==")
    print(f"检查路径 token：{checked} | 死链：{len(dead)} | 凭证残留：{len(cred)}")
    for f, t in dead[:30]:
        print(f"   死链  {f}  ->  {t}")
    for f, i in cred[:10]:
        print(f"   凭证  {f}:L{i}")
    if not dead and not cred:
        print("   ✅ 未发现问题")
    return 0 if not dead else 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    raise SystemExit(main())
