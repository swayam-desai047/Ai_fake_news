"""Code-snippet images for Section 4.1: real excerpts of the repository, highlighted with Pygments
(monokai, dark editor-like panel, real line numbers) and written to docs/final_report/code/*.html.
render_code.js turns each page into code/*.png.

    python3 docs/final_report/gen_code.py && node docs/final_report/render_code.js
"""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import PythonLexer, TypeScriptLexer

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
OUT = HERE / "code"


def find_range(rel, start, end):
    """1-based line range from the first line containing `start` to the first later line containing
    `end` (or `end` lines long when it is an int)."""
    lines = (ROOT / rel).read_text(encoding="utf-8").split("\n")
    i = next(k for k, l in enumerate(lines) if start in l)
    j = i + end - 1 if isinstance(end, int) else next(k for k in range(i, len(lines)) if end in lines[k])
    return i + 1, j + 1


# (key, file, [(start marker, end marker or line count), ...])
SNIPPETS = [
    ("rule_risk", "backend/services/dimension_service.py",
     [("MIN_EVIDENCE_CHARS = 150", "UNCERTAINTY_BAND = (0.4, 0.6)"),
      ("def rule_risk(dims", "return round2(1 - composite), weight")]),
    ("pipeline", "backend/services/analysis_pipeline.py",
     [("rule_score, _ = rule_risk(dims)", "needs_verification = bool(flags)")]),
    ("classifier", "backend/services/ai_service.py",
     [('fake = scores.get(FAKE_LABEL, scores.get("FAKE"))', 16)]),
    ("rss", "backend/services/rss_fetcher.py",
     [("def parse_feed(", "    return out")]),
    ("router", "backend/api/router.py",
     [('@api_router.post("/analyze"', "    return result")]),
    ("repository", "frontend/src/lib/repository.ts",
     [("async function loadDatabaseArticles()", 17)]),
]

CSS = """
body { margin: 0; background: #ffffff; }
.panel { display: inline-block; min-width: 860px; width: max-content; background: #272822; border: 1px solid #1b1c17;
         font-family: 'JetBrains Mono', 'DejaVu Sans Mono', monospace; }
.tabbar { background: #1e1f1c; height: 30px; display: flex; align-items: flex-end; padding-left: 8px; }
.tab { background: #272822; color: #f8f8f2; font: 12.5px 'Liberation Sans', Arial, sans-serif; padding: 7px 16px 7px 14px;
       border-top: 2px solid #e6db74; }
.code { padding: 10px 14px 12px 0; }
.code pre { margin: 0; font-size: 13.5px; line-height: 1.42; color: #f8f8f2; white-space: pre; }
.gap { color: #75715e; padding: 2px 0 2px 14px; font-size: 13px; }
.code span.linenos { color: #8f8a73 !important; display: inline-block; width: 44px; text-align: right; padding-right: 16px;
           user-select: none; background: transparent !important; }
"""


def main():
    OUT.mkdir(exist_ok=True)
    fmt_css = HtmlFormatter(style="monokai").get_style_defs(".code")
    meta = {}
    for key, rel, ranges in SNIPPETS:
        lines = (ROOT / rel).read_text(encoding="utf-8").split("\n")
        lexer = TypeScriptLexer() if rel.endswith(".ts") else PythonLexer()
        parts = []
        spans = []
        for n, (s, e) in enumerate(ranges):
            a, b = find_range(rel, s, e)
            spans.append((a, b))
            src = "\n".join(lines[a - 1:b]) + "\n"
            html = highlight(src, lexer, HtmlFormatter(style="monokai", linenos="inline", linenostart=a, nobackground=True))
            if n:
                parts.append("<div class='gap'>⋮</div>")
            parts.append(html)
        page = (f"<!doctype html><html><head><meta charset='utf-8'><style>{fmt_css}{CSS}</style></head><body>"
                f"<div class='panel'><div class='tabbar'><div class='tab'>{Path(rel).name}</div></div>"
                f"<div class='code'>{''.join(parts)}</div></div></body></html>")
        (OUT / f"{key}.html").write_text(page, encoding="utf-8")
        meta[key] = (rel, spans)
        print(key, rel, spans)
    import json
    (OUT / "meta.json").write_text(json.dumps(meta, indent=1))


if __name__ == "__main__":
    main()
