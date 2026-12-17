# -*- coding: utf-8 -*-
r"""
PDF 成品结构与硬门禁程序化体检脚本（PyMuPDF）
==============================================
支持国赛（cumcm）与美赛（mcm）模式：
  - 每页首行/字符数 → 判断摘要是否单页、正文+附录页码（美赛剔除末页 Report on Use of AI 后 ≤25 页）
  - bbox 检测内容/表格越界 + 图内缩放后 <6 pt 物理字号检查
  - PDF 元数据匿名检查（author/title/subject/keywords 应为空）
  - 传入 --log main.log 检查 Overfull \hbox / Undefined / multiply defined
  - 传入 --tex-dir paper/ 检查 \bibitem 100% 引用完整性、\res/\resf/\ressci 宏键、5+ 位未舍入小数、去 AI 指纹

用法：
  python verify_pdf_metrics.py <论文.pdf> [--mode auto|cumcm|mcm] [--log main.log] [--tex-dir paper/] [关键数字...]
"""
from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from pathlib import Path

import fitz

CM = 28.3465


def detect_mode(doc: fitz.Document, mode: str) -> str:
    if mode in ("cumcm", "mcm"):
        return mode
    p1 = doc[0].get_text() if len(doc) else ""
    if "Summary" in p1 or "MCM/ICM" in p1 or "Keywords:" in p1:
        return "mcm"
    return "cumcm"


def collect_tex_sources(tex_dir: Path) -> str:
    parts = []
    main_tex = tex_dir / "main.tex"
    if main_tex.exists():
        parts.append(main_tex.read_text(encoding="utf-8", errors="replace"))
    sec_dir = tex_dir / "sections"
    if sec_dir.exists():
        for sp in sorted(sec_dir.glob("*.tex")):
            parts.append(sp.read_text(encoding="utf-8", errors="replace"))
    raw = "\n".join(parts)
    return "\n".join(re.sub(r"(?<!\\)%.*$", "", ln) for ln in raw.splitlines())


def verify(
    pdf_path: Path,
    mode: str = "auto",
    log_path: Path | None = None,
    tex_dir: Path | None = None,
    right_margin_cm: float | None = None,
    key_numbers: list[str] | None = None,
) -> int:
    doc = fitz.open(pdf_path)
    mode = detect_mode(doc, mode)
    if right_margin_cm is None:
        right_margin_cm = 1.905 if mode == "mcm" else 3.17  # 0.75 in for MCM, 3.17 cm default for CUMCM
    key_numbers = key_numbers or []

    pages_text = [p.get_text() for p in doc]
    ai_idx = None
    if mode == "mcm":
        for i, t in enumerate(pages_text):
            top_lines = [ln.strip() for ln in t.splitlines() if ln.strip()][:6]
            if i > 1 and any(ln == "Report on Use of AI" for ln in top_lines):
                ai_idx = i
                break
    body_pages = ai_idx if ai_idx is not None else len(doc)
    print(f"[{mode.upper()}] 总页数: {len(doc)} | 计入篇幅限制页数: {body_pages}")

    # 1) 每页首行 + 字符数
    for i, txt in enumerate(pages_text):
        lines = [l for l in txt.split("\n") if l.strip()]
        head = lines[0][:40] if lines else "(空)"
        print(f"  p{i+1}: {head} | {len(txt.strip())} chars")

    # 2) 内容越界与 PyMuPDF 字号扫描（<6pt 图内缩放字号预警）
    limit = doc[0].rect.width - right_margin_cm * CM
    sub6 = Counter()
    for i, page in enumerate(doc):
        words = page.get_text("words")
        if words:
            maxx = max(w[2] for w in words)
            if maxx > limit + 2.0:
                print(f"  [WARN] p{i+1}: max_x={maxx:.1f}pt > 右边界 {limit:.1f}pt")
        for b in page.get_text("dict").get("blocks", []):
            for ln in b.get("lines", []):
                for sp in ln.get("spans", []):
                    st = sp.get("text", "").strip()
                    if st and (len(st) > 1 or st.isalnum()) and sp["size"] < 6.0:
                        sub6[(i + 1, round(sp["size"], 1))] += 1
    if sub6:
        print(f"  [INFO] <6pt 物理渲染 span 共 {sum(sub6.values())} 处（常见于缩放宽图），Top: {sub6.most_common(6)}")

    # 3) 元数据匿名
    md = doc.metadata or {}
    leak = {k: v for k, v in md.items() if v and k in ("title", "author", "subject", "keywords")}
    print(f"  元数据: {'OK(空)' if not leak else 'WARN 有信息: ' + str(leak)}")

    # 4) 关键数字与未定义引用、5+位未舍入小数检查
    full_raw = "\n".join(pages_text)
    full_compact = re.sub(r"\s+", "", full_raw)
    for num in key_numbers:
        print(f"  关键数字 {num}: {full_compact.count(str(num))} 次")
    print(f"  未定义引用(??): {full_compact.count('??')} | 缺失宏([MISSING:]): {full_compact.count('[MISSING:')}")

    floats5 = re.findall(r"(?<![eE\d])\b\d+\.\d{5,}\b", full_raw)
    print(f"  PDF 5+位小数(核查是否仅为DOI): {floats5[:12]}")

    # 5) 首页摘要检查
    p1 = re.sub(r"\s+", "", pages_text[0]) if pages_text else ""
    if mode == "mcm":
        print(f"  第1页含 Keywords: {'Keywords' in p1} | 第2页含 Contents: {'Contents' in pages_text[1]}")
    else:
        print(f"  第1页含 关键词: {'关键词' in p1} | 含 问题重述: {'问题重述' in p1} (应为False)")

    # 6) main.log 检查
    hard_fail = False
    if mode == "mcm" and body_pages > 25:
        print(f"  [FAIL] 美赛计页部分 {body_pages} > 25 页上限")
        hard_fail = True
    if log_path and log_path.exists():
        ltxt = log_path.read_text(encoding="utf-8", errors="replace")
        ov = re.findall(r"Overfull \\hbox.*", ltxt)
        ud = [ln for ln in ltxt.splitlines() if "Undefined" in ln or "multiply defined" in ln]
        print(f"  日志({log_path.name}): Overfull={len(ov)} | Undefined/Multi={len(ud)}")
        for ln in ov[:8]:
            print("    ", ln)
        if ov or ud:
            hard_fail = True

    # 7) .tex 引用与去 AI 指纹检查
    if tex_dir and tex_dir.exists():
        clean_tex = collect_tex_sources(tex_dir)
        bibs = re.findall(r"\\bibitem\{([^}]+)\}", clean_tex)
        cites = {k.strip() for m in re.findall(r"\\cite(?:\[[^\]]*\])?\{([^}]+)\}", clean_tex) for k in m.split(",")}
        uncited = [b for b in bibs if b not in cites]
        print(f"  参考文献: bibitems={len(bibs)} | uncited={uncited}")
        if uncited:
            hard_fail = True
        prose = re.sub(r"\\begin\{verbatim\}.*?\\end\{verbatim\}", "", clean_tex.split(r"\begin{thebibliography}")[0], flags=re.S)
        em_cnt = len(re.findall(r"—", prose))
        bold_items = len(re.findall(r"\\item\s+\\textbf\{", prose))
        ord_cnt = len(re.findall(r"\b(?:First|Second|Third),", prose))
        print(f"  去AI体检: Unicode破折号={em_cnt} | 加粗列表项={bold_items} | First/Second/Third={ord_cnt}")

    return 1 if hard_fail else 0


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="PDF & LaTeX 成品硬门禁体检脚本")
    parser.add_argument("pdf", type=Path, help="论文 PDF 路径")
    parser.add_argument("--mode", choices=["auto", "cumcm", "mcm"], default="auto")
    parser.add_argument("--log", type=Path, default=None, help="主编译日志路径（如 paper/main.log）")
    parser.add_argument("--tex-dir", type=Path, default=None, help="LaTeX 源码目录（如 paper/）")
    parser.add_argument("--margin-cm", type=float, default=None, help="右边距 (cm)")
    parser.add_argument("key_numbers", nargs="*", help="需核查的关键数字")
    args = parser.parse_args()
    return verify(args.pdf, args.mode, args.log, args.tex_dir, args.margin_cm, args.key_numbers)


if __name__ == "__main__":
    raise SystemExit(main())
