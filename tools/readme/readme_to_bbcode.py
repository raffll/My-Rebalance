#!/usr/bin/env python3
"""Convert the README files to colored Nexus Mods BBCode.

Self-contained (no md2nexus). Handles the README syntax used in this repo:
headings (#, ##, ###, ####), 60-dash dividers, *Label* lines, fenced code blocks,
markdown tables (shown as code blocks), bullet lists (one nested level, indented
`  - `) with wrapped continuation lines, paragraphs wrapped at 80 columns, **bold**, `code` (as a color, no font change) and [links](https://...) inline.
nexus_layout() turns the result into the plain-bullet Nexus layout.

Nexus shows every line break, so wrapped paragraph and bullet lines are joined.
Colors are chosen for the dark Nexus page background (see COLORS).
Writes <name>.bbcode next to each README (committed). README.bbcode ends with
CHANGELOG.md as a Changelog section.

Usage:
  python tools/readme/readme_to_bbcode.py
"""
from __future__ import annotations
import os
import re
import sys

MOD_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
READMES = ["README.md", "README - Races & Birthsigns.md"]

COLORS = {
    "title": "#e8c26a",
    "section": "#6fb7e8",
    "subsection": "#8fd18a",
    "label": "#e8a35a",
    "plugin": "#e8c26a",
    "not": "#e57373",
    "code": "#7fd4d4",
}
DIVIDER = re.compile(r"^-{3,}$")


def color(text: str, key: str) -> str:
    return f"[color={COLORS[key]}]{text}[/color]"


def code_span(text: str) -> str:
    return color(text, "code")


def bold(text: str) -> str:
    parts = re.split(r"`([^`]+)`", text)
    body = "".join(code_span(part) if k % 2 else (color(part, "plugin") if part else "")
                   for k, part in enumerate(parts))
    return f"[b]{body}[/b]"


def inline(text: str) -> str:
    text = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r"[url=\2]\1[/url]", text)
    text = re.sub(r"\*\*(.+?)\*\*", lambda m: bold(m.group(1)), text)
    text = re.sub(r"`([^`]+)`", lambda m: code_span(m.group(1)), text)
    text = re.sub(r"\bDoes NOT\b", f"Does [b]{color('NOT', 'not')}[/b]", text)
    return text


def heading(line: str) -> str | None:
    match = re.match(r"^(#{1,4})\s+(.*)$", line)
    if not match:
        return None
    level, text = len(match.group(1)), match.group(2).strip()
    if level == 1:
        return f"[center][size=6][b]{color(text, 'title')}[/b][/size][/center]"
    if level == 2:
        return f"[size=5][b]{color(text, 'section')}[/b][/size]"
    if level == 3:
        return f"[size=4][b]{color(text, 'subsection')}[/b][/size]"
    return f"[size=3][b]{inline(text)}[/b][/size]"


def is_label(line: str) -> bool:
    stripped = line.strip()
    return len(stripped) > 2 and stripped.startswith("*") and stripped.endswith("*") \
        and not stripped.startswith("**")


def table_to_list(rows: list[str]) -> list[str]:
    cells = [[c.strip() for c in row.strip().strip('|').split('|')] for row in rows]
    body = [c for c in cells[2:] if len(c) == 3]
    if len(cells[0]) != 3 or not body:
        return []
    items = [f"[*][b]{color(name, 'plugin')}[/b] ({kind}): {what}" for name, kind, what in body]
    return ["[list]", *items, "[/list]"]


def convert(text: str, keep_code: bool) -> str:
    lines = text.splitlines()
    out: list[str] = []
    paragraph: list[str] = []
    bullets: list[str] = []
    i = 0

    def flush_paragraph() -> None:
        if paragraph:
            out.append(inline(" ".join(part.strip() for part in paragraph)))
            paragraph.clear()

    def flush_bullets() -> None:
        if not bullets:
            return
        out.append("[list]")
        depth = 0
        for level, item in bullets:
            while depth < level:
                out.append("[list]")
                depth += 1
            while depth > level:
                out.append("[/list]")
                depth -= 1
            out.append(f"[*]{inline(item)}")
        out.extend(["[/list]"] * (depth + 1))
        bullets.clear()

    def flush() -> None:
        flush_paragraph()
        flush_bullets()

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        if stripped.startswith("```"):
            flush()
            block = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                block.append(lines[i])
                i += 1
            if keep_code:
                out.append("[code]" + "\n".join(block) + "[/code]")
            i += 1
            continue
        if stripped.startswith("|"):
            flush()
            block = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                block.append(lines[i].rstrip())
                i += 1
            if keep_code:
                out.append("[code]" + "\n".join(block) + "[/code]")
            else:
                out.extend(table_to_list(block))
            continue
        if not stripped:
            flush()
        elif DIVIDER.match(stripped):
            flush()
            out.append("[line]")
        elif heading(stripped):
            flush()
            if stripped.startswith(("### ", "#### ")) and out and out[-1]:
                out.append("")
            out.append(heading(stripped))
            if stripped.startswith("# "):
                out.append("")
        elif is_label(stripped):
            flush()
            if keep_code:
                out.append(f"[i][b]{color(stripped.strip('*'), 'label')}[/b][/i]")
        elif stripped.startswith("- "):
            flush_paragraph()
            level = 1 if line.startswith("  ") and bullets else 0
            bullets.append((level, stripped[2:].strip()))
        elif bullets and line.startswith("  "):
            level, item = bullets[-1]
            bullets[-1] = (level, item + " " + stripped)
        else:
            flush_bullets()
            paragraph.append(stripped)
        i += 1
    flush()
    while out and not out[-1]:
        out.pop()
    return "\n".join(out).replace("[/code]\n", "[/code]") + "\n"


def nexus_layout(bbcode: str) -> str:
    """Nexus draws [list] badly and adds its own gaps around blocks: write
    bullets as plain lines (nested ones after an em space), bold "Label:" lines
    as green labels, code blocks of up to 3 unaligned lines as colored lines, and keep
    exactly one blank line after the title, before each heading, green label
    and short snippet, and between a paragraph and a bullet list."""
    gold, label = COLORS["plugin"], f"[color={COLORS['subsection']}]"
    bbcode = re.sub(r"(?m)^\[b\]\[color=" + re.escape(gold) + r"\](.*:)\[/color\]\[/b\]$",
                    lambda m: f"{label}{m.group(1)}[/color]".replace(f"[color={gold}]", label), bbcode)

    def short_code(match: re.Match) -> str:
        rows = match.group(1).split("\n")
        if len(rows) > 3 or any("  " in row.strip() for row in rows):
            return match.group(0)
        return "\n\x00" + "\n".join(color(row, "code") for row in rows) + "\n"

    bbcode = re.sub(r"\[code\](.*?)\[/code\]", short_code, bbcode, flags=re.S)
    parts, depth = [], 0
    for token in re.split(r"(\[/?list\]|\[\*\])", bbcode):
        if token == "[list]":
            depth += 1
        elif token == "[/list]":
            depth -= 1
        elif token == "[*]":
            parts.append("\n" + ("\u2003\u25e6 " if depth > 1 else "\u2022 "))
        else:
            parts.append(token.strip("\n") if depth else token)
    lines: list[str] = []
    in_code = False
    for line in "".join(parts).split("\n"):
        line = line.rstrip()
        if in_code:
            lines.append(line)
            in_code = "[/code]" not in line
            continue
        if not line:
            continue
        heading_line = line.startswith("[size=") or (line.startswith(label) and line.endswith(":[/color]"))
        snippet = line.startswith("\x00")
        line = line.lstrip("\x00")
        after_list = lines and lines[-1].startswith(("\u2022 ", "\u2003\u25e6 ")) and not line.startswith(("\u2022 ", "\u2003\u25e6 "))
        bullet = line.startswith(("\u2022 ", "\u2003\u25e6 "))
        prev = lines[-1] if lines else ""
        before_list = bullet and prev and not prev.startswith(("\u2022 ", "\u2003\u25e6 ", "[size=", "[i]", label)) \
            and not prev.endswith("[/code]")
        divider = line == "[line]"
        if lines and (heading_line or divider or snippet or after_list or before_list or lines[-1].startswith("[center]")):
            lines.append("")
        lines.append(line)
        in_code = "[code]" in line and "[/code]" not in line
    return "\n".join(lines).replace("[/code]\n", "[/code]") + "\n"


def changelog_section(path: str) -> str:
    """CHANGELOG.md as a markdown Changelog section with one code block, laid
    out like the Stats & Potions Limit page: version, then entries (plugin
    headings are left out)."""
    if not os.path.exists(path):
        return ""
    rows = []
    with open(path, encoding="utf-8-sig") as handle:
        for line in handle.read().splitlines():
            if line.startswith("# "):
                continue
            if line.startswith("## "):
                if rows:
                    rows.append("")
                rows.append(line[3:].strip().strip("[]"))
            elif line.startswith("### "):
                continue
            elif line.strip():
                rows.append(line.rstrip())
    body = "\n".join(rows).strip("\n")
    return f"\n------------------------------------------------------------\n\n## Changelog\n\n```\n{body}\n```\n"


def main() -> int:
    for name in READMES:
        with open(os.path.join(MOD_DIR, name), encoding="utf-8-sig") as handle:
            markdown = handle.read()
        if name == "README.md":
            markdown = markdown.rstrip("\n") + "\n" + changelog_section(os.path.join(MOD_DIR, "CHANGELOG.md"))
        bbcode = nexus_layout(convert(markdown, True))
        out_path = os.path.join(MOD_DIR, os.path.splitext(name)[0] + ".bbcode")
        with open(out_path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(bbcode)
        print(f"{name} -> {out_path} ({len(bbcode)} chars)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
