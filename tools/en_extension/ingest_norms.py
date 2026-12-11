# -*- coding: utf-8 -*-
"""
ingest_norms.py — D8 license gate for external rating data (Winter et al. 2024, NoRaRe…).

A source is ingested only if, in data/en/norms/license_registry.json:
    license_verified == true  AND  compatible_with_cc_by_4 == true
and its raw file exists locally (data/en/norms/raw/, git-ignored).
Otherwise every value stays null in the published dictionary, and the slot records why.
When a license is confirmed later, flip the registry flags, drop the raw file in place and
re-run build_en.py — no code change is needed.
"""
import csv
import json

from en_common import ROOT

REGISTRY = ROOT / "data/en/norms/license_registry.json"


def load_registry():
    reg = json.load(open(REGISTRY, encoding="utf-8"))
    return {k: v for k, v in reg.items() if not k.startswith("_")}


def gate(src):
    """-> (allowed: bool, status: str)"""
    if not src.get("license_verified"):
        return False, "license_unverified"
    if src.get("compatible_with_cc_by_4") is not True:
        return False, "license_incompatible_or_unknown"
    if not (ROOT / src["raw_path"]).exists():
        return False, "raw_file_missing"
    return True, "ingested"


def load_norms():
    """-> {target: {"status", "source", "values": {word: {field: value}}}}"""
    out = {}
    for key, src in load_registry().items():
        allowed, status = gate(src)
        entry = {"source": key, "status": status, "license": src.get("license"), "values": {}}
        if allowed:
            cols = src["columns"]
            with open(ROOT / src["raw_path"], encoding="utf-8-sig", newline="") as f:
                for row in csv.DictReader(f):
                    w = row[cols["word"]].strip().lower()
                    vals = {}
                    for field, col in cols.items():
                        if field == "word":
                            continue
                        try:
                            vals[field] = float(row[col]) if row.get(col) not in (None, "") else None
                        except ValueError:
                            vals[field] = None
                    entry["values"][w] = vals
        out[src["target"]] = entry
    return out


def slot(norms, target, word, fields):
    """Builds the null-tolerant JSON slot for one word."""
    n = norms.get(target, {"status": "not_registered", "source": None, "license": None, "values": {}})
    vals = n["values"].get(word.lower(), {})
    return {**{f: vals.get(f) for f in fields}, "source": n["source"],
            "license": n["license"], "license_status": n["status"]}


if __name__ == "__main__":
    for t, n in load_norms().items():
        print(f"{t}: {n['source']} -> {n['status']} ({len(n['values'])} words)")
