#!/usr/bin/env python3
"""
file_search.py — Content-aware file search for Mac local drives.

Searches documents by theme/keywords found inside the file, not just the filename.
Supports: .docx, .xlsx, .pptx, .pdf, .txt, .md, .csv, .rtf

Usage:
    python3 file_search.py "secure network analytics alarm"
    python3 file_search.py "SNA alarm" --path ~/Documents
    python3 file_search.py "alarm thresholds" --path ~/Desktop --ext xlsx docx
    python3 file_search.py "alarm" --top 20 --snippet 200
"""

import argparse
import os
import re
import sys
import time
import textwrap
from pathlib import Path
from typing import Generator


# ── Colour helpers (ANSI, degrades gracefully if terminal doesn't support it) ──
BOLD   = "\033[1m"
CYAN   = "\033[36m"
GREEN  = "\033[32m"
YELLOW = "\033[33m"
RED    = "\033[31m"
DIM    = "\033[2m"
RESET  = "\033[0m"

def c(text: str, code: str) -> str:
    return f"{code}{text}{RESET}" if sys.stdout.isatty() else text


# ── Text extractors ────────────────────────────────────────────────────────────

def extract_txt(path: Path) -> str:
    try:
        return path.read_text(errors="replace")
    except Exception:
        return ""


def extract_docx(path: Path) -> str:
    try:
        from docx import Document
        doc = Document(path)
        parts = [p.text for p in doc.paragraphs]
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    parts.append(cell.text)
        return "\n".join(parts)
    except Exception:
        return ""


def extract_xlsx(path: Path) -> str:
    try:
        import openpyxl
        wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
        parts = []
        for sheet in wb.worksheets:
            parts.append(f"[Sheet: {sheet.title}]")
            for row in sheet.iter_rows(values_only=True):
                row_text = " | ".join(str(c) for c in row if c is not None)
                if row_text.strip():
                    parts.append(row_text)
        return "\n".join(parts)
    except Exception:
        return ""


def extract_pptx(path: Path) -> str:
    try:
        from pptx import Presentation
        prs = Presentation(path)
        parts = []
        for i, slide in enumerate(prs.slides, 1):
            parts.append(f"[Slide {i}]")
            for shape in slide.shapes:
                if shape.has_text_frame:
                    for para in shape.text_frame.paragraphs:
                        text = para.text.strip()
                        if text:
                            parts.append(text)
        return "\n".join(parts)
    except Exception:
        return ""


def extract_pdf(path: Path) -> str:
    try:
        from pypdf import PdfReader
        reader = PdfReader(path)
        parts = []
        for page in reader.pages:
            text = page.extract_text()
            if text:
                parts.append(text)
        return "\n".join(parts)
    except Exception:
        return ""


def extract_csv(path: Path) -> str:
    return extract_txt(path)


EXTRACTORS = {
    ".docx": extract_docx,
    ".doc":  extract_docx,
    ".xlsx": extract_xlsx,
    ".xls":  extract_xlsx,
    ".pptx": extract_pptx,
    ".ppt":  extract_pptx,
    ".pdf":  extract_pdf,
    ".txt":  extract_txt,
    ".md":   extract_txt,
    ".csv":  extract_csv,
    ".rtf":  extract_txt,
    ".log":  extract_txt,
}


# ── Scoring ────────────────────────────────────────────────────────────────────

def tokenize_query(query: str) -> list[str]:
    """Split query into individual terms, ignoring common stop words."""
    stop = {"a","an","the","is","in","it","of","to","and","or","for","with","on","at","by"}
    tokens = re.findall(r'\b\w+\b', query.lower())
    return [t for t in tokens if t not in stop and len(t) > 1]


def score_content(content: str, terms: list[str], query: str) -> tuple[int, list[str]]:
    """
    Returns (score, list_of_matching_snippets).
    Score is weighted: exact phrase match > all-terms co-occurrence > individual hits.
    """
    lower = content.lower()
    score = 0
    snippets: list[str] = []

    # Exact phrase match (highest value)
    phrase = query.lower().strip()
    phrase_hits = [m.start() for m in re.finditer(re.escape(phrase), lower)]
    if phrase_hits:
        score += 100 * len(phrase_hits)
        for pos in phrase_hits[:3]:
            snippets.append(_snippet(content, pos, len(phrase)))

    # Each individual term
    term_positions: dict[str, list[int]] = {}
    for term in terms:
        hits = [m.start() for m in re.finditer(r'\b' + re.escape(term) + r'\b', lower)]
        if hits:
            score += 10 * len(hits)
            term_positions[term] = hits

    matched_terms = set(term_positions.keys())

    # Bonus if ALL terms appear anywhere in the doc
    if len(matched_terms) == len(terms) and len(terms) > 1:
        score += 50

    # Bonus if multiple terms appear near each other (within 300 chars)
    if len(term_positions) > 1:
        all_positions = sorted(
            (pos, term) for term, positions in term_positions.items() for pos in positions
        )
        for i in range(len(all_positions) - 1):
            if all_positions[i + 1][0] - all_positions[i][0] < 300:
                score += 20
                if len(snippets) < 5:
                    p = all_positions[i][0]
                    snippets.append(_snippet(content, p, 60))

    # Collect individual term snippets if we have none yet
    if not snippets:
        for term, positions in list(term_positions.items())[:3]:
            for pos in positions[:2]:
                snippets.append(_snippet(content, pos, len(term)))

    # Filename-only matches score 0 — we rely on the caller to boost for name hits
    return score, snippets[:5]


def _snippet(text: str, match_pos: int, match_len: int, context: int = 120) -> str:
    """Return a window of text centred on the match position."""
    start = max(0, match_pos - context)
    end   = min(len(text), match_pos + match_len + context)
    raw   = text[start:end].replace("\n", " ").strip()
    # Trim to word boundaries
    if start > 0 and " " in raw[: 10]:
        raw = "…" + raw[raw.index(" "):]
    if end < len(text):
        last_space = raw.rfind(" ")
        if last_space > len(raw) - 15:
            raw = raw[:last_space] + "…"
    return raw


# ── File walker ────────────────────────────────────────────────────────────────

SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv", "venv", ".DS_Store",
             "Library", "Photos Library.photoslibrary"}


def walk_files(root: Path, extensions: set[str]) -> Generator[Path, None, None]:
    for dirpath, dirnames, filenames in os.walk(root):
        # Prune directories we never want to descend into
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")]
        for fname in filenames:
            p = Path(dirpath) / fname
            if p.suffix.lower() in extensions:
                yield p


# ── Main search ───────────────────────────────────────────────────────────────

def search(query: str, root: Path, extensions: set[str], top_n: int, snippet_len: int) -> list[dict]:
    terms = tokenize_query(query)
    if not terms:
        print(c("No usable search terms found in query.", RED))
        return []

    print(c(f"\nSearching in: {root}", DIM))
    print(c(f"Terms:        {', '.join(terms)}", DIM))
    print(c(f"Extensions:   {', '.join(sorted(extensions))}\n", DIM))

    results = []
    file_count = 0
    start = time.time()

    for path in walk_files(root, extensions):
        file_count += 1
        # Progress ticker every 50 files
        if file_count % 50 == 0:
            print(c(f"  Scanned {file_count} files…", DIM), end="\r")

        ext = path.suffix.lower()
        extractor = EXTRACTORS.get(ext)
        if not extractor:
            continue

        content = extractor(path)
        score, snippets = score_content(content, terms, query)

        # Also boost score if query terms appear in the filename itself
        name_lower = path.name.lower()
        name_score = sum(10 for t in terms if t in name_lower)
        score += name_score

        if score > 0:
            results.append({
                "path":     path,
                "score":    score,
                "snippets": snippets,
                "size":     path.stat().st_size,
                "mtime":    path.stat().st_mtime,
            })

    elapsed = time.time() - start
    print(c(f"  Scanned {file_count} files in {elapsed:.1f}s", DIM) + "          ")

    results.sort(key=lambda r: r["score"], reverse=True)
    return results[:top_n]


# ── Display ────────────────────────────────────────────────────────────────────

def human_size(n: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.0f} {unit}"
        n /= 1024
    return f"{n:.1f} TB"


def display_results(results: list[dict], query: str, snippet_len: int) -> None:
    terms = tokenize_query(query)

    if not results:
        print(c("\nNo matches found.", YELLOW))
        print("Tips:")
        print("  • Try fewer or broader terms (e.g. 'alarm' instead of 'SNA alarm thresholds')")
        print("  • Add --path to search a wider folder (e.g. --path ~)")
        print("  • Add more extensions with --ext pdf txt")
        return

    print(c(f"\n{'─' * 70}", DIM))
    print(c(f"  {len(results)} result(s) for: ", BOLD) + c(f'"{query}"', CYAN))
    print(c(f"{'─' * 70}\n", DIM))

    for i, r in enumerate(results, 1):
        path   = r["path"]
        score  = r["score"]
        size   = human_size(r["size"])
        mtime  = time.strftime("%Y-%m-%d", time.localtime(r["mtime"]))
        folder = str(path.parent).replace(str(Path.home()), "~")

        # Header line
        rank_badge = c(f"[{i}]", BOLD)
        name_str   = c(path.name, GREEN + BOLD)
        meta       = c(f"  score={score}  {size}  {mtime}", DIM)
        print(f"{rank_badge} {name_str}{meta}")
        print(c(f"    {folder}/", DIM))

        # Snippets
        seen: set[str] = set()
        for snippet in r["snippets"][:3]:
            if not snippet or snippet in seen:
                continue
            seen.add(snippet)
            # Highlight matched terms in the snippet
            highlighted = snippet
            for term in terms:
                highlighted = re.sub(
                    r'(?i)\b(' + re.escape(term) + r')\b',
                    c(r'\1', YELLOW + BOLD),
                    highlighted
                )
            wrapped = textwrap.fill(highlighted, width=90,
                                    initial_indent="    │ ",
                                    subsequent_indent="    │ ")
            print(c("    │", DIM) + " " + c("…", DIM))
            print(wrapped)

        print()


# ── CLI ────────────────────────────────────────────────────────────────────────

DEFAULT_EXTENSIONS = {".docx", ".doc", ".xlsx", ".xls", ".pptx", ".ppt",
                      ".pdf", ".txt", ".md", ".csv", ".rtf"}


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Search Mac files by content — not just filename.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=textwrap.dedent("""
        Examples:
          python3 file_search.py "secure network analytics alarm"
          python3 file_search.py "SNA alarm" --path ~/Documents
          python3 file_search.py "alarm thresholds" --path ~ --ext xlsx docx pdf
          python3 file_search.py "salt typhoon" --top 20
        """)
    )
    parser.add_argument("query",
                        help="Theme, phrase, or keywords to search for inside files")
    parser.add_argument("--path", "-p",
                        default=str(Path.home() / "Documents"),
                        help="Root folder to search (default: ~/Documents)")
    parser.add_argument("--ext", "-e", nargs="+",
                        help="File extensions to include (e.g. xlsx docx pdf). "
                             "Omit for all supported types.")
    parser.add_argument("--top", "-n", type=int, default=10,
                        help="Max results to show (default: 10)")
    parser.add_argument("--snippet", "-s", type=int, default=120,
                        help="Characters of context per snippet (default: 120)")

    args = parser.parse_args()

    root = Path(args.path).expanduser().resolve()
    if not root.exists():
        print(c(f"Error: path does not exist: {root}", RED))
        sys.exit(1)

    if args.ext:
        extensions = {"." + e.lstrip(".").lower() for e in args.ext}
    else:
        extensions = DEFAULT_EXTENSIONS

    results = search(args.query, root, extensions, args.top, args.snippet)
    display_results(results, args.query, args.snippet)


if __name__ == "__main__":
    main()
