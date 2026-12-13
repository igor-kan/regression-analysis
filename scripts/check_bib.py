#!/usr/bin/env python3
"""Verify every entry in references.bib resolves via Crossref and matches its title,
and scan chapter QMD files for [NEEDS SOURCE] markers.
"""
from __future__ import annotations

import pathlib
import re
import sys
import time
import unicodedata
import requests
import yaml


ROOT = pathlib.Path(__file__).resolve().parent.parent
BIB_PATH = ROOT / "references.bib"
QUARTO_YML = ROOT / "_quarto.yml"
USER_AGENT = "OpenTextbookQualityGate/1.0 (https://github.com/igor-kan)"


def normalize_text(text: str) -> str:
    text = unicodedata.normalize("NFKD", text)
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = text.replace("{", "").replace("}", "")
    text = re.sub(r"[^a-zA-Z0-9\s]", " ", text.lower())
    return re.sub(r"\s+", " ", text).strip()


def extract_braced_value(body: str, start: int) -> tuple[str, int]:
    depth = 0
    i = start
    out: list[str] = []
    while i < len(body):
        ch = body[i]
        if ch == "{":
            if depth > 0:
                out.append(ch)
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return "".join(out), i + 1
            out.append(ch)
        else:
            out.append(ch)
        i += 1
    raise ValueError("Unclosed brace in BibTeX entry")


def parse_bib_entries(bib_text: str) -> list[dict[str, str]]:
    entries: list[dict[str, str]] = []
    pattern = re.compile(r"@(\w+)\s*\{\s*([^,\s]+)\s*,", re.MULTILINE)
    pos = 0
    while True:
        m = pattern.search(bib_text, pos)
        if not m:
            break
        entry_type = m.group(1).lower()
        key = m.group(2)
        if entry_type in {"comment", "preamble", "string"}:
            pos = m.end()
            continue
        brace_open = bib_text.find("{", m.start())
        full_block, next_pos = extract_braced_value(bib_text, brace_open)
        fields_str = full_block[full_block.find(",") + 1 :]
        fields: dict[str, str] = {"_key": key, "_type": entry_type}
        i = 0
        while i < len(fields_str):
            fm = re.match(r"\s*([a-zA-Z_][a-zA-Z0-9_-]*)\s*=\s*", fields_str[i:])
            if not fm:
                i += 1
                continue
            fname = fm.group(1).lower()
            val_start = i + fm.end()
            if val_start >= len(fields_str):
                break
            if fields_str[val_start] == "{":
                val, end_idx = extract_braced_value(fields_str, val_start)
                i = end_idx
            elif fields_str[val_start] == '"':
                end_q = fields_str.find('"', val_start + 1)
                val = fields_str[val_start + 1 : end_q]
                i = end_q + 1
            else:
                comma = fields_str.find(",", val_start)
                if comma == -1:
                    val = fields_str[val_start:].strip()
                    i = len(fields_str)
                else:
                    val = fields_str[val_start:comma].strip()
                    i = comma + 1
            fields[fname] = re.sub(r"\s+", " ", val.strip())
        entries.append(fields)
        pos = next_pos
    return entries


def fetch_crossref_title(doi: str) -> str:
    url = f"https://api.crossref.org/works/{doi}"
    for attempt in range(4):
        resp = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=20)
        if resp.status_code == 200:
            msg = resp.json().get("message", {})
            titles = msg.get("title") or []
            if not titles:
                raise RuntimeError(f"Crossref returned no title for DOI {doi}")
            return str(titles[0])
        if resp.status_code in (429, 500, 502, 503, 504):
            time.sleep(1.5 * (2**attempt))
            continue
        raise RuntimeError(f"Crossref lookup failed for DOI {doi}: HTTP {resp.status_code}")
    raise RuntimeError(f"Crossref lookup timed out/rate-limited for DOI {doi}")


def check_needs_source() -> list[str]:
    errors: list[str] = []
    cfg = yaml.safe_load(QUARTO_YML.read_text(encoding="utf-8"))
    for ch in cfg.get("book", {}).get("chapters", []):
        p = ROOT / ch
        if not p.exists():
            continue
        text = p.read_text(encoding="utf-8")
        count = text.count("[NEEDS SOURCE]")
        if count > 0:
            fm_match = re.match(r"^---\s*\n(.*?)\n---", text, re.DOTALL)
            fm = yaml.safe_load(fm_match.group(1)) if fm_match else {}
            status = fm.get("status", "draft")
            print(f"[INFO] {ch}: {count} [NEEDS SOURCE] marker(s) (status={status})")
            if status == "verified":
                errors.append(f"{ch} has status 'verified' but still contains {count} [NEEDS SOURCE] marker(s)")
    return errors


def main() -> int:
    if not BIB_PATH.exists():
        print(f"ERROR: Missing {BIB_PATH}", file=sys.stderr)
        return 1

    entries = parse_bib_entries(BIB_PATH.read_text(encoding="utf-8"))
    if not entries:
        print("ERROR: references.bib contains zero entries", file=sys.stderr)
        return 1

    failures: list[str] = []
    for entry in entries:
        key = entry["_key"]
        doi = entry.get("doi", "").strip()
        bib_title = entry.get("title", "").strip()
        if not doi:
            failures.append(f"@{entry['_type']}{{{key}}}: missing 'doi' field")
            continue
        if not bib_title:
            failures.append(f"@{entry['_type']}{{{key}}}: missing 'title' field")
            continue
        try:
            cr_title = fetch_crossref_title(doi)
        except Exception as exc:
            failures.append(f"@{entry['_type']}{{{key}}} ({doi}): {exc}")
            continue

        norm_bib = normalize_text(bib_title)
        norm_cr = normalize_text(cr_title)
        if norm_bib != norm_cr and norm_bib not in norm_cr and norm_cr not in norm_bib:
            failures.append(
                f"@{entry['_type']}{{{key}}} ({doi}): title mismatch\n"
                f"  BibTeX:   {bib_title!r}\n"
                f"  Crossref: {cr_title!r}"
            )
        else:
            print(f"[OK] @{key}: DOI {doi} verified ({cr_title})")
        time.sleep(0.2)

    failures.extend(check_needs_source())

    if failures:
        print("\nBibliography verification FAILED:", file=sys.stderr)
        for f in failures:
            print(f" - {f}", file=sys.stderr)
        return 1

    print(f"All {len(entries)} BibTeX entries verified via Crossref.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
