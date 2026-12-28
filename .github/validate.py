#!/usr/bin/env python3
"""Repo self-check for CI (standard library only).

Checks, on every push/PR:
  1. every *.svg is well-formed XML
  2. every *.json parses
  3. every local link / <img src> in markdown resolves to a file that exists
  4. every local markdown link with a #fragment resolves to a heading slug
     that exists in the target markdown file (GitHub slug rule: lowercase,
     umlauts and ss are kept, spaces become '-', punctuation is dropped)

Exit 0 = clean. No third-party dependencies.
"""

from __future__ import annotations

import json
import os
import re
import sys
from urllib.parse import unquote

# NOTE: only files that live INSIDE this repository are parsed (never untrusted uploads),
# and the parser is used for well-formedness only -- XXE / billion-laughs are not part of
# this repo's threat model. Standard library only, by design (no CI dependencies).
import xml.etree.ElementTree as ET  # noqa: S405

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIRS = {".git"}

md_link_re = re.compile(r"\]\(([^)]+)\)")
img_src_re = re.compile(r'<img[^>]*?\bsrc="([^"]+)"')
heading_re = re.compile(r"^#{1,6}\s+(.*?)\s*#*\s*$")
inline_link_re = re.compile(r"!?\[([^\]]*)\]\([^)]*\)")
errors: list[str] = []
anchor_cache: dict[str, set[str]] = {}


def walk():
    for dp, dns, fns in os.walk(ROOT):
        dns[:] = [d for d in dns if d not in SKIP_DIRS]
        for fn in fns:
            yield os.path.join(dp, fn)


def rel(p: str) -> str:
    return os.path.relpath(p, ROOT).replace("\\", "/")


def is_external(target: str) -> bool:
    return target.startswith(("http://", "https://", "mailto:", "tel:", "#", "data:"))


def slugify(heading: str) -> str:
    """GitHub-style heading slug: lowercase, keep unicode word chars, spaces -> '-'."""
    text = inline_link_re.sub(r"\1", heading).replace("`", "")
    text = text.strip().lower()
    text = re.sub(r"[^\w\s-]", "", text)  # \w is unicode-aware: umlauts and ss survive
    return re.sub(r"\s", "-", text)


def anchors_for(md_path: str) -> set[str]:
    """Heading slugs of a markdown file, code fences ignored, duplicates get -1, -2."""
    cached = anchor_cache.get(md_path)
    if cached is not None:
        return cached
    slugs: set[str] = set()
    seen: dict[str, int] = {}
    in_fence = False
    with open(md_path, encoding="utf-8") as fh:
        for line in fh:
            stripped = line.strip()
            if stripped.startswith(("```", "~~~")):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            m = heading_re.match(stripped)
            if not m:
                continue
            base = slugify(m.group(1))
            n = seen.get(base, 0)
            seen[base] = n + 1
            slugs.add(base if n == 0 else f"{base}-{n}")
    anchor_cache[md_path] = slugs
    return slugs


for path in walk():
    if path.endswith(".svg"):
        try:
            ET.parse(path)
        except Exception as e:  # noqa: BLE001
            errors.append(f"SVG not well-formed: {rel(path)}: {e}")
    elif path.endswith(".json"):
        try:
            with open(path, encoding="utf-8") as fh:
                json.load(fh)
        except Exception as e:  # noqa: BLE001
            errors.append(f"JSON invalid: {rel(path)}: {e}")
    elif path.endswith(".md"):
        text = open(path, encoding="utf-8").read()
        targets = md_link_re.findall(text) + img_src_re.findall(text)
        for raw in targets:
            cleaned = raw.strip().strip("<>").strip()
            target_part, has_frag, fragment = cleaned.partition("#")
            target = target_part.strip()
            fragment = unquote(fragment.strip()) if has_frag else ""
            if target and is_external(target):
                continue
            if not target and not fragment:
                continue
            resolved = (
                os.path.normpath(os.path.join(os.path.dirname(path), target)) if target else path
            )
            if not os.path.exists(resolved):
                errors.append(f"broken local link in {rel(path)}: {raw}")
                continue
            if fragment and resolved.endswith(".md"):
                if fragment.lower() not in anchors_for(resolved):
                    errors.append(f"broken anchor in {rel(path)}: {raw}")

if errors:
    print("Repo self-check FAILED:")
    print("\n".join(f"  - {e}" for e in errors))
    sys.exit(1)

print("OK: all SVGs well-formed, all JSON valid, all local links resolve, all anchors exist")
