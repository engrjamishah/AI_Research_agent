"""Turn a finished report into downloadable files."""

import html
import re

import markdown


def to_markdown(data: dict) -> str:
    sources = "\n".join(
        f"{i}. [{s['title']}]({s['url']})" for i, s in enumerate(data["sources"], 1)
    )
    return f"{data['report']}\n\n## Sources\n\n{sources}\n"


def to_html(data: dict) -> str:
    """A clean web page. Open it and press Ctrl+P to save it as a PDF."""
    # Neutralise raw HTML and unsafe links coming from the model or the web
    safe = to_markdown(data).replace("&", "&amp;").replace("<", "&lt;")
    safe = re.sub(r"\]\(\s*(?!https?://)[^)]*\)", "]", safe)
    body = markdown.markdown(safe, extensions=["tables", "sane_lists"])
    return f"""<!doctype html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(data['topic'])}</title>
<style>body{{font-family:system-ui,sans-serif;max-width:760px;margin:40px auto;padding:0 20px;
line-height:1.65;color:#1f2430}}h1,h2{{color:#3b2fb0}}a{{color:#2563eb;word-break:break-word}}
table{{border-collapse:collapse}}td,th{{border:1px solid #ccc;padding:6px 10px}}</style>
</head><body dir="auto">{body}</body></html>"""
