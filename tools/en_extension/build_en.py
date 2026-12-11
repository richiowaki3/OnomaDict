# -*- coding: utf-8 -*-
"""
build_en.py — Builds the 4th language dictionary (English, EN) of OnomaDict.

Two-layer architecture (docs/design_english_extension.md):
  ① shared hub  : Category A–C (x1–x12) + CIELAB — frozen definitions of @821c601
  ② EN layer    : lexical/semantic axes, sound-symbolism/iconicity axes, English rhythm axes
                  (the latter projected onto Category D x13–x16 by English-only rules)

Reads : data/en/lexicon/en_lexicon_v1.csv, data/en/subdict/*.v1.csv,
        data/en/norms/license_registry.json (+ raw norms only if license-gated in),
        data/jp/…_jp.json and data/kr/…_kr.json (read-only, for cross-language bridges)
Writes: data/en/onomatopoeia_dictionary_en.json, data/en/onomatopoeia_dictionary_en.csv
Never writes any pre-existing OnomaDict file.
"""
import csv
import json
import sys

sys.path.insert(0, __import__("os").path.dirname(__file__))
from en_common import ROOT, JP_CSV_COLS, load_hub, nearest  # noqa: E402
from en_rhythm import analyse, project_d, TEMPLATES, OVERRIDE_RANGE  # noqa: E402
from en_projection import (Subdict, project_a, project_bc, intensity_of, tone_of, domain_of,  # noqa: E402
                           W_SRC, A_BASE)
from ingest_norms import load_norms, slot  # noqa: E402
from verbnet_check import load_verbnet, check  # noqa: E402

SCHEMA_VERSION = "en-1.0"
LEXICON = ROOT / "data/en/lexicon/en_lexicon_v1.csv"
OUT_JSON = ROOT / "data/en/onomatopoeia_dictionary_en.json"
OUT_CSV = ROOT / "data/en/onomatopoeia_dictionary_en.csv"
SENSORY_FIELDS = ["auditory", "gustatory", "haptic", "interoceptive", "olfactory", "visual"]

EN_CSV_COLS = [
    "language", "lang_code",
    # lexical / semantic axes
    "en_entry_type", "en_entry_tags", "en_verbnet_class", "en_verbnet_predicates", "en_verbnet_status",
    "en_pie_root", "en_pie_action", "en_pie_status", "en_image_schema",
    # sound symbolism / iconicity axes
    "en_phonestheme_onset", "en_phonestheme_coda", "en_units_used", "en_iconicity_score",
    "en_iconicity_license_status", "en_sensory_modality", "en_sensory_norms_license_status",
    # English rhythm axes (source of x13–x16)
    "en_arpabet", "en_stress_pattern", "en_syllables", "en_foot", "en_rhythm_template", "en_rhythm_bit",
    "en_redup_type", "en_ablaut_pattern", "en_suffix", "en_coda_class", "en_iteration_count",
    "en_regularity_override", "en_override_reason",
    # cross-language bridges on the shared hub
    "en_ja_bridge", "en_kr_bridge",
]


def split(s):
    return [t for t in (s or "").split("|") if t]


def read_lexicon():
    with open(LEXICON, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    words = [r["word"] for r in rows]
    dup = {w for w in words if words.count(w) > 1}
    if dup:
        raise ValueError(f"duplicate headwords: {dup}")
    return rows


def build():
    sub = Subdict()
    norms = load_norms()
    vn = load_verbnet()
    hubs = {lang: load_hub(lang) for lang in ("JP", "KR")}
    entries, rows = [], []
    for lx in read_lexicon():
        lex = {
            "verbnet_predicates": split(lx["verbnet_predicates"]),
            "image_schema": split(lx["image_schema"]),
            "pie_action": lx["pie_action"] or None,
            "sensory_modality": split(lx["sensory_modality"]),
        }
        # ---- layer ②: English rhythm axes -> Category D ----
        rh = analyse(lx["orth_parts"], lx["arpabet"])
        if lx["regularity_override"]:
            v = int(lx["regularity_override"])
            if not OVERRIDE_RANGE[0] <= v <= OVERRIDE_RANGE[1] or not lx["override_reason"]:
                raise ValueError(f"{lx['word']}: x16 override must be 6-8 with a reason (D2)")
            rh["regularity_override"] = {"value": v, "reason": lx["override_reason"], "status": "manual"}
        x13, x14, x15, x16, d_trace = project_d(rh)
        # ---- layer ① projection: A–C ----
        bc, units = project_bc(rh, sub)
        effort, a_contrib = project_a(lex, units, sub)
        hub = {"x1": effort["weight"], "x2": effort["time"], "x3": effort["space"], "x4": effort["flow"],
               "x5": bc["hardness"], "x6": bc["moisture"], "x7": bc["freq_norm"], "x8": bc["decay"],
               "x9": bc["reynolds_norm"]}
        ja, kr = nearest(hub, hubs["JP"]), nearest(hub, hubs["KR"])
        vn_status, vn_found = check(lx["word"], lx["verbnet_class"], lx["verbnet_status"], vn)
        p0_units = sub.resolve_part(rh["parts"][0])[0]
        onset_ph = next((u for u in p0_units if u.endswith("-") and u in sub.units), None)
        coda_ph = next((u for u in p0_units if u.startswith("-") and u in sub.units), None)
        icon = slot(norms, "iconicity", lx["word"], ["score", "n"])
        sens = slot(norms, "sensory_norms", lx["word"], SENSORY_FIELDS)
        flags = ["EN_V1_PRIOR"]
        if rh["regularity_override"]:
            flags.append("EN_X16_OVERRIDE")
        if bc["color_provisional"]:
            flags.append("色はモデル導出の暫定値")
        morph_label, morph_text, _ = TEMPLATES[rh["rhythm_template"]]
        rationale = (f"EN units {'+'.join(units)}; Effort from VerbNet[{lx['verbnet_predicates'] or '-'}], "
                     f"ImageSchema[{lx['image_schema'] or '-'}], PIE[{lx['pie_action'] or 'imitative/none'}]; "
                     f"D from EN rhythm {rh['rhythm_template']} (foot {rh['foot']}, stress {rh['stress_pattern']}).")
        extended = {k: bc[k] for k in ("reynolds", "reynolds_norm", "boyle", "temp_code", "temp_ord",
                                       "color_hex", "lab")}
        entry = {
            # ---- shared-hub record: same keys/order/types as data/jp full JSON ----
            "word": lx["word"], "language": "EN", "lang_code": "en",
            "pronunciation_romaji": lx["word"], "meaning_en": lx["meaning_en"],
            "category": lx["category"], "domain": domain_of(lex), "polarity": "Neutral",
            "intensity": intensity_of(rh), "tone": tone_of(rh, sub), "morphology": morph_text,
            "stem_origin": lx["stem_origin"], "ipa": lx["ipa"],
            "effort": effort,
            "acoustic": {k: bc[k] for k in ("hardness", "moisture", "freq_hz", "freq_norm", "decay")},
            "extended": extended,
            "phrasing": {"accent": x13, "contour": x14, "meter": x15, "regularity": x16},
            "rationale": rationale, "flags": "; ".join(flags), "morph_type": morph_label,
            # ---- layer ②: English-only axes ----
            "en": {
                "schema_version": SCHEMA_VERSION,
                "entry_type": lx["entry_type"], "entry_tags": split(lx["entry_tags"]),
                "verbnet_class": lx["verbnet_class"] or None,
                "verbnet_predicates": lex["verbnet_predicates"], "verbnet_status": vn_status,
                "verbnet_classes_found": vn_found,
                "pie_root": lx["pie_root"] or None, "pie_action": lex["pie_action"],
                "pie_status": lx["pie_status"],
                "image_schema": lex["image_schema"],
                "phonestheme_onset": onset_ph, "phonestheme_coda": coda_ph,
                "iconicity_score": icon["score"], "iconicity": icon,
                "sensory_modality": lex["sensory_modality"], "sensory_norms": sens,
                "rhythm": rh,
                "ja_bridge": ja, "kr_bridge": kr,
                "derivation": {
                    "units_used": units, "effort_base": A_BASE, "effort_contrib": a_contrib,
                    "source_weights": W_SRC, "d_trace": d_trace,
                    "status": "prior_pending_realaudio",
                },
            },
        }
        entries.append(entry)
        lab = extended["lab"]
        ov = rh["regularity_override"]
        rows.append({
            "word": lx["word"], "pronunciation_romaji": lx["word"], "meaning_en": lx["meaning_en"],
            "category": entry["category"], "domain": entry["domain"], "polarity": "Neutral",
            "intensity": entry["intensity"], "tone": entry["tone"], "morphology": morph_text,
            "stem_origin": lx["stem_origin"], "ipa_clean": lx["ipa"],
            "x1": effort["weight"], "x2": effort["time"], "x3": effort["space"], "x4": effort["flow"],
            "x5": bc["hardness"], "x6": bc["moisture"], "x7_hz": bc["freq_hz"], "x7_norm": bc["freq_norm"],
            "x8": bc["decay"], "x9_re": bc["reynolds"], "x9_norm": bc["reynolds_norm"], "x10": bc["boyle"],
            "x11": bc["temp_code"], "x11_ord": bc["temp_ord"], "x12": bc["color_hex"],
            "L": lab[0], "a": lab[1], "b": lab[2], "rationale": rationale, "flags": entry["flags"],
            "x13_accent": x13, "x14_contour": x14, "x15_meter": x15, "x16_regularity": x16,
            "morph_type": morph_label,
            "language": "EN", "lang_code": "en",
            "en_entry_type": lx["entry_type"], "en_entry_tags": lx["entry_tags"],
            "en_verbnet_class": lx["verbnet_class"], "en_verbnet_predicates": lx["verbnet_predicates"],
            "en_verbnet_status": vn_status, "en_pie_root": lx["pie_root"], "en_pie_action": lx["pie_action"],
            "en_pie_status": lx["pie_status"], "en_image_schema": lx["image_schema"],
            "en_phonestheme_onset": onset_ph or "", "en_phonestheme_coda": coda_ph or "",
            "en_units_used": "|".join(units),
            "en_iconicity_score": "" if icon["score"] is None else icon["score"],
            "en_iconicity_license_status": icon["license_status"],
            "en_sensory_modality": lx["sensory_modality"],
            "en_sensory_norms_license_status": sens["license_status"],
            "en_arpabet": lx["arpabet"], "en_stress_pattern": rh["stress_pattern"],
            "en_syllables": rh["syllables"], "en_foot": rh["foot"],
            "en_rhythm_template": rh["rhythm_template"], "en_rhythm_bit": rh["rhythm_bit"],
            "en_redup_type": rh["redup_type"], "en_ablaut_pattern": rh["ablaut_pattern"] or "",
            "en_suffix": rh["suffix"] or "", "en_coda_class": rh["parts"][0]["coda_class"],
            "en_iteration_count": rh["iteration_count"],
            "en_regularity_override": ov["value"] if ov else "", "en_override_reason": ov["reason"] if ov else "",
            "en_ja_bridge": "|".join(f"{b['word']}:{b['distance']}" for b in ja),
            "en_kr_bridge": "|".join(f"{b['word']}:{b['distance']}" for b in kr),
        })

    with open(OUT_JSON, "w", encoding="utf-8", newline="\n") as f:
        json.dump(entries, f, ensure_ascii=False, indent=2)
        f.write("\n")
    with open(OUT_CSV, "w", encoding="utf-8", newline="") as f:   # UTF-8 no BOM, LF (= data/jp CSV)
        w = csv.DictWriter(f, fieldnames=JP_CSV_COLS + EN_CSV_COLS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"EN dictionary: {len(entries)} entries -> {OUT_JSON.relative_to(ROOT)}, {OUT_CSV.relative_to(ROOT)}")
    print("norms gate: " + ", ".join(f"{t}={n['status']}" for t, n in norms.items()))
    print("verbnet: " + ("not present (manual status kept)" if vn is None else "checked"))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    build()
