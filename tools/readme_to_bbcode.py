#!/usr/bin/env python3
"""Convert the README files to Nexus Mods BBCode with md2nexus.

The READMEs are wrapped at 80 columns, and Nexus shows every line break, so
wrapped paragraph and bullet lines are joined first (code blocks, tables and
labels stay as they are). Writes docs/generated/<name>.bbcode (not committed).

Usage:
  python tools/readme_to_bbcode.py [--md2nexus D:/tes3conv/md2nexus.exe]
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys

MOD_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
READMES = ["README.md", "README - Races & Birthsigns.md"]
OUT_DIR = os.path.join(MOD_DIR, "docs", "generated")


def is_block_start(line: str) -> bool:
    stripped = line.strip()
    return (not stripped or stripped.startswith(("#", "|", "```", "- ", "* ")) or stripped.startswith("---")
            or (stripped.startswith("*") and stripped.endswith("*")))


def join_wrapped(text: str) -> str:
    out: list[str] = []
    in_code = False
    for line in text.splitlines():
        if line.strip().startswith("```"):
            in_code = not in_code
            out.append(line)
            continue
        if in_code:
            out.append(line)
            continue
        continuation = (out and out[-1].strip() and not out[-1].strip().startswith(("#", "|", "```"))
                        and not out[-1].strip().startswith("---") and not is_block_start(line))
        if continuation:
            out[-1] = out[-1].rstrip() + " " + line.strip()
        else:
            out.append(line)
    return "\n".join(out) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--md2nexus", default="D:/tes3conv/md2nexus.exe")
    args = ap.parse_args()
    os.makedirs(OUT_DIR, exist_ok=True)
    for name in READMES:
        with open(os.path.join(MOD_DIR, name), encoding="utf-8-sig") as handle:
            joined = join_wrapped(handle.read())
        result = subprocess.run([args.md2nexus], input=joined.encode("utf-8"), capture_output=True, timeout=60)
        if result.returncode != 0:
            print(f"md2nexus failed on {name}: {result.stderr.decode(errors='replace')}", file=sys.stderr)
            return 1
        out_path = os.path.join(OUT_DIR, os.path.splitext(name)[0] + ".bbcode")
        with open(out_path, "wb") as handle:
            handle.write(result.stdout)
        print(f"{name} -> {out_path} ({len(result.stdout)} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
