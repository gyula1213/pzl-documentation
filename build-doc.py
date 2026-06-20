from pathlib import Path
import re
import html
import shutil

ROOT = Path(__file__).resolve().parent
MD_DIR = ROOT / "md"
OUT_DIR = ROOT / "out"
PUBLISH_DIR = ROOT / "publish"
LANGS = ["hu", "en"]

STYLE = """
:root { --fg:#222; --muted:#666; --line:#ddd; --bg:#fff; --soft:#f7f7f7; --accent:#195b8a; }
body { font-family: system-ui, -apple-system, Segoe UI, Arial, sans-serif; color:var(--fg); background:var(--bg); margin:0; line-height:1.55; }
header { background:#f2f5f7; border-bottom:1px solid var(--line); padding:24px 34px; }
main { max-width:1050px; margin:0 auto; padding:28px 32px 70px; }
h1 { margin:0 0 8px; font-size:2rem; }
h2 { margin-top:38px; padding-top:18px; border-top:1px solid var(--line); }
h3 { margin-top:24px; }
a { color:var(--accent); text-decoration:none; }
a:hover { text-decoration:underline; }
.langbar { float:right; font-size:.95rem; }
.lead { color:var(--muted); }
img { max-width:100%; border:1px solid var(--line); border-radius:8px; background:white; }
pre { background:var(--soft); border:1px solid var(--line); border-radius:8px; padding:14px 16px; overflow:auto; }
code { font-family: Consolas, Menlo, monospace; }
details { margin:14px 0; }
summary { cursor:pointer; color:var(--accent); font-weight:600; }
footer { max-width:1050px; margin:0 auto; padding:20px 32px 50px; color:var(--muted); border-top:1px solid var(--line); }
"""

def filter_language(text: str, lang: str) -> str:
    lines = text.splitlines()
    out = []
    i = 0
    while i < len(lines):
        m = re.match(r"^:::lang\s+([A-Za-z0-9_-]+)\s*$", lines[i])
        if not m:
            out.append(lines[i])
            i += 1
            continue
        block_lang = m.group(1)
        i += 1
        block = []
        while i < len(lines) and lines[i].strip() != ":::":
            block.append(lines[i])
            i += 1
        if i < len(lines) and lines[i].strip() == ":::":
            i += 1
        if block_lang == lang:
            out.extend(block)
    return "\n".join(out)

def slugify(text: str) -> str:
    s = text.lower()
    s = re.sub(r"[^\w\s.-]", "", s, flags=re.UNICODE)
    s = re.sub(r"\s+", "-", s.strip())
    return s or "section"

def convert_inline(text: str) -> str:
    text = html.escape(text)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", r'<img src="\2" alt="\1">', text)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', text)
    return text

def md_to_html(md: str) -> tuple[str, str]:
    lines = md.splitlines()
    html_lines = []
    title = "PZL documentation"
    in_code = False
    code_lang = ""
    code_buf = []
    in_ul = False

    def close_ul():
        nonlocal in_ul
        if in_ul:
            html_lines.append("</ul>")
            in_ul = False

    for line in lines:
        if line.startswith("```"):
            if not in_code:
                close_ul()
                in_code = True
                code_lang = line[3:].strip()
                code_buf = []
            else:
                code = html.escape("\n".join(code_buf))
                cls = f' class="language-{html.escape(code_lang)}"' if code_lang else ""
                html_lines.append(f"<pre><code{cls}>{code}</code></pre>")
                in_code = False
            continue

        if in_code:
            code_buf.append(line)
            continue

        stripped = line.strip()
        if not stripped:
            close_ul()
            continue

        if stripped.startswith("<details") or stripped.startswith("</details") or stripped.startswith("<summary") or stripped.startswith("</summary"):
            close_ul()
            html_lines.append(line)
            continue

        m = re.match(r"^(#{1,6})\s+(.+)$", line)
        if m:
            close_ul()
            level = len(m.group(1))
            heading = m.group(2).strip()
            if level == 1:
                title = heading
            anchor = slugify(heading)
            html_lines.append(f'<h{level} id="{anchor}">{convert_inline(heading)}</h{level}>')
            continue

        if stripped == "---":
            close_ul()
            html_lines.append("<hr>")
            continue

        if stripped.startswith("- "):
            if not in_ul:
                html_lines.append("<ul>")
                in_ul = True
            html_lines.append(f"<li>{convert_inline(stripped[2:])}</li>")
            continue

        close_ul()
        html_lines.append(f"<p>{convert_inline(line)}</p>")

    close_ul()
    return title, "\n".join(html_lines)

def page_template(title: str, body: str, lang: str, filename: str) -> str:
    other = "en" if lang == "hu" else "hu"
    other_label = "EN" if other == "en" else "HU"
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<link rel="stylesheet" href="../style.css">
</head>
<body>
<header>
<div class="langbar"><a href="../{other}/{filename}">{other_label}</a></div>
<h1>{html.escape(title)}</h1>
<p class="lead"><a href="index.html">PZL documentation</a></p>
</header>
<main>
{body}
</main>
<footer>PZL documentation – generated from Markdown</footer>
</body>
</html>"""

def build():
    if PUBLISH_DIR.exists():
        shutil.rmtree(PUBLISH_DIR)
    PUBLISH_DIR.mkdir(parents=True)
    (PUBLISH_DIR / "style.css").write_text(STYLE, encoding="utf-8")
    if OUT_DIR.exists():
        shutil.copytree(OUT_DIR, PUBLISH_DIR / "out")

    md_files = sorted(MD_DIR.glob("*.md"))
    for lang in LANGS:
        lang_dir = PUBLISH_DIR / lang
        lang_dir.mkdir(parents=True, exist_ok=True)
        for md_file in md_files:
            raw = md_file.read_text(encoding="utf-8")
            filtered = filter_language(raw, lang)
            title, body = md_to_html(filtered)
            html_name = "index.html" if md_file.name == "index.md" else md_file.with_suffix(".html").name
            (lang_dir / html_name).write_text(page_template(title, body, lang, html_name), encoding="utf-8")

    (PUBLISH_DIR / "index.html").write_text("""<!doctype html>
<html lang="hu">
<head>
<meta charset="utf-8">
<meta http-equiv="refresh" content="0; url=hu/index.html">
<title>PZL documentation</title>
</head>
<body>
<p><a href="hu/index.html">Magyar</a> | <a href="en/index.html">English</a></p>
</body>
</html>""", encoding="utf-8")
    print("Generated:", PUBLISH_DIR)

if __name__ == "__main__":
    build()
