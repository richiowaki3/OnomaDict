# -*- coding: utf-8 -*-
"""
en_projection.py — Projection of English lexical / sound-symbolic axes (layer ②) onto the
shared hub Category A–C (x1–x12) + CIELAB (layer ①). Category definitions are frozen;
only the English -> hub mapping rules live here (design §4.1–4.2).
"""
import csv
import math

from en_common import ROOT, HZ_RANGE, RE_RANGE, TEMP_ORD, clip, r09, freq_norm, reynolds_norm, hex_to_lab
from en_rhythm import CONS_CLASS

PHONESTHEMES = ROOT / "data/en/subdict/phonesthemes_en.v1.csv"
PHONEME_CLASSES = ROOT / "data/en/subdict/phoneme_classes_en.v1.csv"

# ---- Category A source tables: delta (weight, time, space, flow) ----
VN_PRED = {
    "emit_sound": (0, 1, 0, 0), "emit_light": (-2, 0, -1, -2), "motion": (0, 0, 0, -1),
    "manner": (0, 0, -2, 0), "path_rel": (0, 0, 2, 0), "contact": (1, 1, 1, 0),
    "exert_force": (2, 1, 1, 2), "has_possession": (0, 0, 1, 2),
}
IMAGE_SCHEMA = {
    "FORCE": (2, 1, 1, 1), "CONTACT": (1, 1, 1, 0), "PATH": (0, 0, 2, -1),
    "CYCLE": (-1, 0, -1, -1), "SURFACE": (-1, -1, -1, -1), "CONTAINMENT": (0, 0, 1, 2),
    "BALANCE": (0, -1, -2, 1), "VERTICALITY": (1, 0, 1, 0), "LINK": (0, 0, 0, 2),
}
PIE_ACTION = {
    "seize": (1, 1, 2, 3), "shine": (-2, 0, -1, -2), "slide": (-1, -1, -1, -2),
    "weave_to_and_fro": (0, 0, -2, 0), "strike": (3, 3, 2, 1), "turn_bend": (0, 0, -2, 1),
}
W_SRC = {"verbnet": 1.0, "image_schema": 0.8, "pie": 0.5, "phonestheme": 0.7}
A_BASE = 4.5
MODALITY_DOMAIN = {
    "haptic": "Texture & Touch", "visual": "Color & Light", "kinesthetic": "Dynamics & Motion",
    "auditory": "Dynamics & Motion", "gustatory": "Taste & Flavor", "olfactory": "Smell & Odor",
    "interoceptive": "Physiology & Body",
}
ABS_KEYS = ("x5", "x6", "x8", "x10")
PROVISIONAL_COLOR = "#808080"
W_PHONESTHEME, W_FALLBACK = 2.0, 1.0


def _rows(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


class Subdict:
    def __init__(self):
        self.units = {r["unit"]: r for r in _rows(PHONESTHEMES)}
        self.classes, self.vowel_class = {}, {}
        for r in _rows(PHONEME_CLASSES):
            self.classes[r["class"]] = r
            for m in r["members"].split():
                if r["role"] == "modifier":
                    self.vowel_class[m] = r["class"]
        self.cons_class = {}
        for r in self.classes.values():
            if r["role"] == "absolute":
                for m in r["members"].split():
                    self.cons_class[m] = r["class"]
        self.onsets = sorted((u for u, r in self.units.items() if r["position"] == "onset"),
                             key=len, reverse=True)
        self.codas = sorted((u for u, r in self.units.items() if r["position"] == "coda"),
                            key=len, reverse=True)

    def weight(self, unit):
        """Phonesthemes (meaning-bearing) count double vs. phoneme-class fallbacks."""
        return W_PHONESTHEME if unit in self.units else W_FALLBACK

    def row(self, unit):
        return self.units.get(unit) or self.classes[unit]

    def resolve_part(self, part):
        """-> list of (unit_name, kind) with kind in absolute/modifier."""
        orth, used = part["orth"], []
        on = next((u for u in self.onsets if orth.startswith(u.rstrip("-"))), None)
        if on:
            used.append(on)
        elif part["onset"]:
            used.append(self.cons_class[part["onset"][0]])
        stem = orth[:-2] if part["suffix"] else orth
        co = next((u for u in self.codas if stem.endswith(u.lstrip("-"))), None)
        if co:
            used.append(co)
        elif part["coda"]:
            used.append(self.cons_class[part["coda"][-1]])
        mods = ([part["suffix"]] if part["suffix"] else []) + [self.vowel_class[part["nucleus"]]]
        return used, mods


def project_bc(rhythm, sub):
    per_part, units_used = [], []
    for part in rhythm["parts"]:
        absu, mods = sub.resolve_part(part)
        units_used += absu + mods
        rows = [sub.row(u) for u in absu]
        wts = [sub.weight(u) for u in absu]
        tw = sum(wts)
        v = {k: sum(w * float(r[k]) for w, r in zip(wts, rows)) / tw for k in ABS_KEYS}
        v["hz"] = 10 ** (sum(w * math.log10(float(r["x7_hz"])) for w, r in zip(wts, rows)) / tw)
        v["re"] = 10 ** (sum(w * math.log10(float(r["x9_re"])) for w, r in zip(wts, rows)) / tw)
        v["temp"] = next((r.get("temp_code") for r in rows if r.get("temp_code")), None)
        v["color"] = next((r.get("color_hex") for r in rows if r.get("color_hex")), None)
        for u in mods:
            m = sub.row(u)
            for k in ABS_KEYS:
                v[k] += float(m[k])
            v["hz"] *= float(m["x7_hz"])
            v["re"] *= float(m["x9_re"])
        per_part.append(v)
    n = len(per_part)
    hz = round(clip(10 ** (sum(math.log10(p["hz"]) for p in per_part) / n), HZ_RANGE), 1)
    re = round(clip(10 ** (sum(math.log10(p["re"]) for p in per_part) / n), RE_RANGE), 1)
    temp = next((p["temp"] for p in per_part if p["temp"]), "0")
    color = next((p["color"] for p in per_part if p["color"]), None)
    bc = {
        "hardness": r09(sum(p["x5"] for p in per_part) / n),
        "moisture": r09(sum(p["x6"] for p in per_part) / n),
        "freq_hz": hz, "freq_norm": freq_norm(hz),
        "decay": r09(sum(p["x8"] for p in per_part) / n),
        "reynolds": re, "reynolds_norm": reynolds_norm(re),
        "boyle": r09(sum(p["x10"] for p in per_part) / n),
        "temp_code": temp, "temp_ord": TEMP_ORD[temp],
        "color_hex": color or PROVISIONAL_COLOR, "lab": hex_to_lab(color or PROVISIONAL_COLOR),
        "color_provisional": color is None,
    }
    return bc, list(dict.fromkeys(units_used))


def project_a(lex, units_used, sub):
    contrib, counts = {}, {}

    def add(src, vec, w=1.0):
        counts[src] = counts.get(src, 0) + w
        acc = contrib.setdefault(src, [0.0] * 4)
        for i in range(4):
            acc[i] += vec[i]

    for p in lex["verbnet_predicates"]:
        add("verbnet", VN_PRED[p])
    for s in lex["image_schema"]:
        add("image_schema", IMAGE_SCHEMA[s])
    if lex["pie_action"]:
        add("pie", PIE_ACTION[lex["pie_action"]])
    for u in units_used:
        r, w = sub.row(u), sub.weight(u)
        add("phonestheme", tuple(w * float(r[k]) for k in ("dA_weight", "dA_time", "dA_space", "dA_flow")), w)
    mean = {s: [x / counts[s] for x in c] for s, c in contrib.items()}
    total = [A_BASE + sum(W_SRC[s] * c[i] for s, c in mean.items()) for i in range(4)]
    a = [r09(t) for t in total]
    return ({"weight": a[0], "time": a[1], "space": a[2], "flow": a[3]},
            {s: [round(W_SRC[s] * x, 2) for x in c] for s, c in mean.items()})


def intensity_of(rhythm):
    first = rhythm["parts"][0]["arpabet"].split()[0].rstrip("012")
    voiced = first in {"B", "D", "G", "V", "DH", "Z", "ZH", "JH", "M", "N", "NG", "L", "R", "W", "Y"} \
        or first not in CONS_CLASS
    return "Voiced (Heavy)" if voiced else "Unvoiced (Light)"


def tone_of(rhythm, sub):
    cls = {sub.vowel_class[p["nucleus"]] for p in rhythm["parts"]}
    if len(cls) > 1:
        return "Neutral"
    c = cls.pop()
    return "Dark Tone" if c == "V:back_low" else "Neutral" if c == "V:mid" else "Bright Tone"


def domain_of(lex):
    if "motion" in lex["verbnet_predicates"]:
        return "Dynamics & Motion"
    return MODALITY_DOMAIN[lex["sensory_modality"][0]]
