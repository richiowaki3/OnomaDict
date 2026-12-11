# -*- coding: utf-8 -*-
"""
en_rhythm.py — Layer ② (English-only): rhythm / prosody axes of the EN dictionary and
their projection onto Category D (x13–x16).

No Japanese morphology/accent rule is reused. The English axes are derived from the
ARPAbet transcription (CMUdict conventions) and orthographic reduplicant parts:
  stress pattern (stress-timed feet), syllable structure (coda class, vowel length),
  frequentative suffix (-er / -le), and reduplication type (ablaut / rhyme / identical).
"""

VOWELS = {"AA", "AE", "AH", "AO", "AW", "AY", "EH", "ER", "EY", "IH", "IY", "OW", "OY", "UH", "UW"}
LONG_VOWELS = {"IY", "UW", "OW", "AA", "AO", "EY", "AY", "AW", "OY"}
CONS_CLASS = {
    **{p: "stop" for p in ("P", "T", "K", "B", "D", "G")},
    **{p: "affricate" for p in ("CH", "JH")},
    **{p: "fricative" for p in ("S", "Z", "SH", "ZH", "F", "V", "TH", "DH", "HH")},
    **{p: "nasal" for p in ("M", "N", "NG")},
    **{p: "liquid" for p in ("L", "R")},
    **{p: "glide" for p in ("W", "Y")},
}
VOICED = {"B", "D", "G", "V", "DH", "Z", "ZH", "JH", "M", "N", "NG", "L", "R", "W", "Y"} | VOWELS

TEMPLATES = {  # code -> (morph_type label, morphology text, rhythm bit)
    "ABLAUT_REDUP": ("ABLAUT_REDUP(母音交代反復)", "Ablaut Reduplication", 1),
    "RHYME_REDUP": ("RHYME_REDUP(押韻反復)", "Rhyme Reduplication", 2),
    "IDENT_REDUP": ("IDENT_REDUP(同一反復)", "Identical Reduplication", 4),
    "FREQUENTATIVE": ("FREQUENTATIVE(反復接尾辞-er/-le)", "Frequentative Suffix (-er/-le)", 8),
    "IMPULSE_MONO": ("IMPULSE_MONO(単音節・閉鎖衝撃)", "Closed Monosyllable (stop/affricate coda)", 16),
    "RESONANT_MONO": ("RESONANT_MONO(単音節・鼻音共鳴)", "Monosyllable (nasal coda)", 32),
    "SUSTAINED_MONO": ("SUSTAINED_MONO(単音節・持続)", "Monosyllable (fricative/liquid/open coda)", 64),
    "POLY_OTHER": ("POLY_OTHER(多音節その他)", "Polysyllable", 128),
}
REDUP_TEMPLATES = {"ABLAUT_REDUP", "RHYME_REDUP", "IDENT_REDUP"}
OVERRIDE_RANGE = (6, 8)  # D2: semantic-irregularity overrides of x16


def phones(arpabet_part):
    return arpabet_part.split()


def base(p):
    return p.rstrip("012")


def is_vowel(p):
    return base(p) in VOWELS


def suffix_of(orth, ph):
    """Frequentative suffix detected from orthography AND phonology (ER0 / AH0 L final)."""
    b = [base(p) for p in ph]
    if orth.endswith("er") and ph[-1] == "ER0":
        return "-er"
    if orth.endswith("le") and len(ph) >= 2 and b[-1] == "L" and ph[-2] == "AH0":
        return "-le"
    return None


def analyse_part(orth, arpa):
    ph = phones(arpa)
    vidx = [i for i, p in enumerate(ph) if is_vowel(p)]
    stress = "".join(ph[i][-1] for i in vidx)
    # stressed nucleus: first primary, else first secondary, else first vowel
    sv = next((i for i in vidx if ph[i].endswith("1")),
              next((i for i in vidx if ph[i].endswith("2")), vidx[0]))
    onset = [base(p) for p in ph[:vidx[0]]]
    nxt = next((i for i in vidx if i > sv), len(ph))
    coda = [base(p) for p in ph[sv + 1:nxt]]          # incl. ambisyllabic C in trochees
    coda = [c for c in coda if c not in VOWELS]
    last = coda[-1] if coda else None
    coda_class = CONS_CLASS.get(last, "open") if last else "open"
    rime = [base(p) for p in ph[sv:]]
    return {
        "orth": orth, "arpabet": arpa, "stress": stress, "syllables": len(vidx),
        "onset": onset, "onset_size": len(onset), "nucleus": base(ph[sv]),
        "vowel_length": "long" if base(ph[sv]) in LONG_VOWELS else "short",
        "coda": coda, "coda_class": coda_class, "rime": rime,
        "suffix": suffix_of(orth, ph), "primary": "1" in stress,
    }


def foot_of(stress):
    return {"1": "mono", "2": "mono", "10": "trochee", "20": "trochee", "100": "dactyl",
            "01": "iamb", "02": "iamb"}.get(stress, "other")


def analyse(orth_parts, arpabet):
    """orth_parts: 'tick|tock'; arpabet: 'T IH1 K - T AA1 K' -> English rhythm axes."""
    o = orth_parts.split("|")
    a = [s.strip() for s in arpabet.split(" - ")]
    if len(o) != len(a):
        raise ValueError(f"orth/arpabet part mismatch: {orth_parts} / {arpabet}")
    parts = [analyse_part(x, y) for x, y in zip(o, a)]
    p0 = parts[0]
    redup, ablaut = "none", None
    if len(parts) == 2:
        p1 = parts[1]
        if p0["arpabet"] == p1["arpabet"]:
            redup = "ident"
        elif p0["onset"] == p1["onset"] and p0["nucleus"] != p1["nucleus"]:
            redup, ablaut = "ablaut", f"{p0['nucleus']}>{p1['nucleus']}"
        elif p0["onset"] != p1["onset"] and p0["rime"] == p1["rime"]:
            redup = "rhyme"
    suffix = next((p["suffix"] for p in parts if p["suffix"]), None)
    primary_idx = next((i for i, p in enumerate(parts) if p["primary"]), 0)
    if redup != "none":
        template = {"ablaut": "ABLAUT_REDUP", "rhyme": "RHYME_REDUP", "ident": "IDENT_REDUP"}[redup]
        foot = "double_" + foot_of(p0["stress"])
    elif suffix:
        template, foot = "FREQUENTATIVE", foot_of(p0["stress"])
    elif p0["syllables"] == 1:
        cc = p0["coda_class"]
        template = ("IMPULSE_MONO" if cc in ("stop", "affricate") else
                    "RESONANT_MONO" if cc == "nasal" else "SUSTAINED_MONO")
        foot = "mono"
    else:
        template, foot = "POLY_OTHER", foot_of(p0["stress"])
    return {
        "stress_pattern": "-".join(p["stress"] for p in parts),
        "syllables": sum(p["syllables"] for p in parts),
        "foot": foot,
        "primary_stress_part": primary_idx,
        "parts": [{k: p[k] for k in ("orth", "arpabet", "stress", "onset", "nucleus", "vowel_length",
                                     "coda", "coda_class", "suffix")} for p in parts],
        "rhythm_template": template,
        "rhythm_bit": TEMPLATES[template][2],
        "redup_type": redup,
        "ablaut_pattern": ablaut,
        "suffix": suffix,
        "iteration_count": len(parts),
        "iterative": len(parts) > 1 or suffix is not None,
        "max_onset_cluster": parts[primary_idx]["onset_size"],
        "regularity_override": None,
    }


# ---- projection English rhythm axes -> Category D (x13–x16) ------------------------------
FOOT_X13 = {"mono": 2, "trochee": 3, "dactyl": 3, "iamb": 6, "other": 4}
TEMPLATE_X14 = {"IMPULSE_MONO": 5, "RESONANT_MONO": 7, "SUSTAINED_MONO": 6, "FREQUENTATIVE": 6,
                "ABLAUT_REDUP": 5, "RHYME_REDUP": 5, "IDENT_REDUP": 5, "POLY_OTHER": 5}


def project_d(r):
    """Returns (x13, x14, x15, x16, trace). All rules are English-specific (design §4.3)."""
    t = r["rhythm_template"]
    foot = r["foot"].replace("double_", "")
    trace = {}
    # x13 Accent (0 impulse-leading .. 9 impact-lagging): stress-timed foot position
    x13 = FOOT_X13.get(foot, 4) + (1 if r["foot"].startswith("double_") else 0)
    trace["x13"] = [f"foot:{r['foot']}={x13}"]
    if r["primary_stress_part"] > 0:
        x13 += 2; trace["x13"].append("primary stress on later part +2")
    if r["max_onset_cluster"] >= 3:
        x13 += 1; trace["x13"].append("s+C+C onset pre-roll +1")
    if t == "SUSTAINED_MONO":
        x13 += 1; trace["x13"].append("sustained coda swell +1")
    # x14 Contour (0 accelerating .. 9 decelerating)
    x14 = TEMPLATE_X14[t] if foot != "iamb" else 3
    trace["x14"] = [f"template:{t}" if foot != "iamb" else "iamb=3 (rising)"]
    # x15 Meter (0 single shot .. 9 dense repetition)
    if t in REDUP_TEMPLATES:
        x15 = 5 + (2 if r["suffix"] else 0) + (1 if r["iteration_count"] >= 3 else 0)
    elif t == "FREQUENTATIVE":
        x15 = 6
    else:
        x15 = 0
    trace["x15"] = [f"iteration_count={r['iteration_count']}, suffix={r['suffix']}"]
    # x16 Regularity (0 regular .. 9 irregular): D2
    if r["regularity_override"]:
        x16 = r["regularity_override"]["value"]
        trace["x16"] = [f"override {x16}: {r['regularity_override']['reason']}"]
    else:
        x16 = 1 if t in REDUP_TEMPLATES else 3 if t == "FREQUENTATIVE" else 0
        trace["x16"] = [f"rule:{t}={x16}" + (" (D2 ablaut principle)" if t == "ABLAUT_REDUP" else "")]
    clamp = lambda v: int(min(9, max(0, v)))
    return clamp(x13), clamp(x14), clamp(x15), clamp(x16), trace
