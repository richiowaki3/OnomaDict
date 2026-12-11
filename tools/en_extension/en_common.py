# -*- coding: utf-8 -*-
"""
en_common.py — Layer ① (shared hub): frozen definitions of Category A–C (x1–x12) + CIELAB,
taken unchanged from OnomaDict @821c601, plus cross-language adapters for comparison.

Nothing here writes files. Frozen formulas were verified against all 2,061 rows of
data/onomatopoeia_dictionary.csv (see docs/design_english_extension.md §1.3).
"""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

# ---- frozen definitions -------------------------------------------------------------
HZ_RANGE = (100.0, 3500.0)
RE_RANGE = (100.0, 20000.0)
TEMP_ORD = {"ccc": 0, "cc": 1, "c": 2, "mc": 3, "0": 4, "mh": 5, "h": 6, "hh": 7, "hhh": 8}
INT09_JSON = {  # nested path -> flat column
    ("effort", "weight"): "x1", ("effort", "time"): "x2", ("effort", "space"): "x3",
    ("effort", "flow"): "x4", ("acoustic", "hardness"): "x5", ("acoustic", "moisture"): "x6",
    ("acoustic", "decay"): "x8", ("extended", "boyle"): "x10",
    ("phrasing", "accent"): "x13_accent", ("phrasing", "contour"): "x14_contour",
    ("phrasing", "meter"): "x15_meter", ("phrasing", "regularity"): "x16_regularity",
}
# The 36 columns of data/jp/onomatopoeia_dictionary_jp.csv, in order (validator re-checks).
JP_CSV_COLS = ["word", "pronunciation_romaji", "meaning_en", "category", "domain", "polarity",
               "intensity", "tone", "morphology", "stem_origin", "ipa_clean", "x1", "x2", "x3", "x4",
               "x5", "x6", "x7_hz", "x7_norm", "x8", "x9_re", "x9_norm", "x10", "x11", "x11_ord",
               "x12", "L", "a", "b", "rationale", "flags", "x13_accent", "x14_contour", "x15_meter",
               "x16_regularity", "morph_type"]


def freq_norm(hz):
    """x7_norm = 9*(log10 Hz - 2)/(log10 3500 - 2), 2 decimals."""
    return round(9 * (math.log10(hz) - 2) / (math.log10(3500) - 2), 2)


def reynolds_norm(re):
    """x9_norm = 9*(log10 Re - 2)/(log10 20000 - 2), 2 decimals."""
    return round(9 * (math.log10(re) - 2) / (math.log10(20000) - 2), 2)


def hex_to_lab(hx):
    """sRGB (D65) -> CIELAB, 1 decimal (same convention as existing data, incl. -0.0)."""
    r, g, b = [int(hx[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    lin = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = lin(r), lin(g), lin(b)
    X = 0.4124564 * r + 0.3575761 * g + 0.1804375 * b
    Y = 0.2126729 * r + 0.7151522 * g + 0.0721750 * b
    Z = 0.0193339 * r + 0.1191920 * g + 0.9503041 * b
    f = lambda t: t ** (1 / 3) if t > (6 / 29) ** 3 else t / (3 * (6 / 29) ** 2) + 4 / 29
    fx, fy, fz = f(X / 0.95047), f(Y / 1.0), f(Z / 1.08883)
    return [round(116 * fy - 16, 1), round(500 * (fx - fy), 1), round(200 * (fy - fz), 1)]


def r09(x):
    """Round half up and clip to the frozen integer range 0-9."""
    return int(min(9, max(0, math.floor(x + 0.5))))


def clip(x, lo_hi):
    return min(lo_hi[1], max(lo_hi[0], x))


# ---- cross-language comparison on the shared hub (A–C only) ---------------------------
# Weights = onoma/onoma_analyzer_v6.py DIST_AXES minus x16 (Category D is language-specific).
BRIDGE_W = {"x1": 1.0, "x2": 1.0, "x3": 0.4, "x4": 0.5, "x5": 1.0, "x6": 0.8, "x7": 1.0,
            "x8": 1.0, "x9": 0.7}


def hub_from_nested(e):
    return {"x1": e["effort"]["weight"], "x2": e["effort"]["time"], "x3": e["effort"]["space"],
            "x4": e["effort"]["flow"], "x5": e["acoustic"]["hardness"], "x6": e["acoustic"]["moisture"],
            "x7": e["acoustic"]["freq_norm"], "x8": e["acoustic"]["decay"],
            "x9": e["extended"]["reynolds_norm"]}


def hub_from_flat(e):
    return {"x1": e["x1"], "x2": e["x2"], "x3": e["x3"], "x4": e["x4"], "x5": e["x5"], "x6": e["x6"],
            "x7": e["x7_norm"], "x8": e["x8"], "x9": e["x9_norm"]}


# AF is excluded: its x-values are 0–1 strings and x7_hz exceeds the 100–3500 range
# (design §1.5-2), so it is not on the same scale as the hub without a re-scaling decision.
LANG_SOURCES = {
    "JP": ("data/jp/onomatopoeia_dictionary_jp.json", hub_from_nested),
    "KR": ("data/kr/onomatopoeia_dictionary_kr.json", hub_from_flat),
}


def load_hub(lang):
    path, adapter = LANG_SOURCES[lang]
    data = json.load(open(ROOT / path, encoding="utf-8"))
    return [(e["word"], adapter(e)) for e in data]


def nearest(vec, hub, k=3):
    scored = sorted(
        (math.sqrt(sum(w * (vec[a] - q[a]) ** 2 for a, w in BRIDGE_W.items())), word)
        for word, q in hub)
    out, seen = [], set()
    vecs = dict(hub)
    for d, w in scored:
        key = tuple(vecs[w][a] for a in BRIDGE_W)   # collapse inflected forms with identical vectors
        if key in seen:
            continue
        seen.add(key)
        out.append({"word": w, "distance": round(d, 3), "rank": len(out) + 1})
        if len(out) == k:
            break
    return out
