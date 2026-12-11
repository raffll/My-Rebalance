#!/usr/bin/env python3
"""Render the generated BBCode files as HTML for a quick look before posting.

Approximates the Nexus Mods description page (dark background, sizes 1-6).
Handles the tags readme_to_bbcode.py writes: b, i, color, size, center, font,
line, list/*, code. Every line break is shown, as on Nexus.
Reads the *.bbcode files in the repo root, writes docs/generated/<name>.html.

Usage:
  python tools/readme/readme_to_bbcode.py && python tools/readme/bbcode_preview.py
"""
from __future__ import annotations
import glob
import html
import os
import re
import sys

MOD_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
GEN_DIR = os.path.join(MOD_DIR, "docs", "generated")
SIZES = {"1": "10px", "2": "12px", "3": "14px", "4": "18px", "5": "24px", "6": "32px"}
STYLE = """
body { background: #1d1d1d; color: #d0d0d0; font: 14px/1.5 "Segoe UI", Arial, sans-serif;
       max-width: 1100px; margin: 24px auto; padding: 0 24px; }
pre { background: #121212; border: 1px solid #333; padding: 8px 12px; margin: 4px 0;
      font: 13px/1.35 Consolas, "Courier New", monospace; color: #d8d8d8; overflow-x: auto; }
hr { border: 0; border-top: 1px solid #444; margin: 8px 0; }
ul { margin: 2px 0; padding-left: 24px; }
"""


def render(text: str) -> str:
    parts = re.split(r"(\[code\].*?\[/code\])", text, flags=re.S)
    out = []
    for part in parts:
        if part.startswith("[code]"):
            out.append("<pre>" + html.escape(part[6:-7]) + "</pre>")
            continue
        s = html.escape(part, quote=False)
        s = s.replace("[list]\n", "<ul>").replace("[list]", "<ul>")
        s = re.sub(r"\[/list\]\n?", "</ul>", s)
        s = re.sub(r"\[\*\](.*?)(?=\[\*\]|\[/?list\]|<ul>|</ul>|\n|$)", r"<li>\1</li>", s, flags=re.S)
        s = re.sub(r"\[line\]\n?", "<hr>", s)
        s = re.sub(r"\[center\](.*?)\[/center\]", r'<div style="text-align:center">\1</div>', s, flags=re.S)
        s = re.sub(r"\[size=(\d)\](.*?)\[/size\]",
                   lambda m: f'<span style="font-size:{SIZES[m.group(1)]}">{m.group(2)}</span>', s, flags=re.S)
        s = re.sub(r"\[color=(#[0-9a-fA-F]{6})\](.*?)\[/color\]", r'<span style="color:\1">\2</span>', s, flags=re.S)
        s = re.sub(r"\[font=([^\]]+)\](.*?)\[/font\]", r'<span style="font-family:\1">\2</span>', s, flags=re.S)
        s = re.sub(r"\[b\](.*?)\[/b\]", r"<b>\1</b>", s, flags=re.S)
        s = re.sub(r"\[i\](.*?)\[/i\]", r"<i>\1</i>", s, flags=re.S)
        s = s.replace("</li>\n", "</li>").replace("<ul>\n", "<ul>")
        s = s.replace("</div>\n", "</div>")
        out.append(s.replace("\n", "<br>\n"))
    return "".join(out)


def main() -> int:
    files = sorted(glob.glob(os.path.join(MOD_DIR, "*.bbcode")))
    os.makedirs(GEN_DIR, exist_ok=True)
    if not files:
        print("No .bbcode files; run tools/readme/readme_to_bbcode.py first.", file=sys.stderr)
        return 1
    for path in files:
        with open(path, encoding="utf-8") as handle:
            body = render(handle.read())
        title = os.path.splitext(os.path.basename(path))[0]
        out_path = os.path.join(GEN_DIR, title + ".html")
        with open(out_path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(f"<!doctype html><html><head><meta charset='utf-8'><title>{html.escape(title)}</title>"
                         f"<style>{STYLE}</style></head><body>{body}</body></html>\n")
        print(f"{path} -> {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
