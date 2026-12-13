#!/usr/bin/env python3
"""Validate chapter front-matter status, CODEOWNERS, alt text, and static PDF fallbacks."""
from __future__ import annotations

import pathlib
import re
import sys
import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
QUARTO_YML = ROOT / "_quarto.yml"
CODEOWNERS = ROOT / ".github" / "CODEOWNERS"
VALID_STATUSES = {"draft", "reviewed", "verified"}


def parse_front_matter(text: str) -> dict:
    m = re.match(r"^---\s*\n(.*?)\n---", text, re.DOTALL)
    if not m:
        return {}
    return yaml.safe_load(m.group(1)) or {}


def main() -> int:
    errors: list[str] = []

    if not CODEOWNERS.exists():
        errors.append("Missing .github/CODEOWNERS")

    cfg = yaml.safe_load(QUARTO_YML.read_text(encoding="utf-8"))
    if cfg.get("execute", {}).get("freeze") is not False:
        errors.append("_quarto.yml must set `execute: freeze: false` so code always executes in CI")

    chapters = cfg.get("book", {}).get("chapters", [])
    if not chapters:
        errors.append("No chapters listed in _quarto.yml")

    for rel in chapters:
        path = ROOT / rel
        if not path.exists():
            errors.append(f"Listed chapter missing: {rel}")
            continue
        text = path.read_text(encoding="utf-8")
        fm = parse_front_matter(text)
        status = fm.get("status")
        if status not in VALID_STATUSES:
            errors.append(f"{rel}: front matter `status` must be one of {sorted(VALID_STATUSES)}, got {status!r}")

        # Verify markdown images have non-empty alt text
        for img in re.finditer(r"!\[(.*?)\]\(([^)]+)\)", text):
            alt_text = img.group(1).strip()
            has_fig_alt = "fig-alt=" in text[img.end() : img.end() + 200]
            if len(alt_text) < 5 and not has_fig_alt:
                errors.append(f"{rel}: image {img.group(2)!r} lacks descriptive alt text")

        # Verify plotting code cells specify fig-alt
        for cell in re.finditer(r"```\{python\}(.*?)```", text, re.DOTALL):
            body = cell.group(1)
            if ("plt.show" in body or "plt.subplots" in body or "fig.savefig" in body) and "#| fig-alt:" not in body:
                errors.append(f"{rel}: plotting Python cell is missing `#| fig-alt:` option")

        # Verify interactive widgets have HTML wrapper and PDF static fallback
        has_interactive = any(tok in text for tok in ("```{pyodide}", "```{webr}", "<iframe"))
        if has_interactive:
            if 'when-format="html"' not in text:
                errors.append(f"{rel}: interactive block must be wrapped in `.content-visible when-format='html'`")
            if 'when-format="pdf"' not in text:
                errors.append(f"{rel}: interactive block must provide a static fallback under `when-format='pdf'`")

    if errors:
        print("Chapter quality gate FAILED:", file=sys.stderr)
        for err in errors:
            print(f" - {err}", file=sys.stderr)
        return 1

    print(f"All {len(chapters)} chapters passed status, alt-text, and static-fallback checks.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
