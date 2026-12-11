# -*- coding: utf-8 -*-
"""
validate_en.py — Validates the EN dictionary (4th language) against:
  ① shared-hub invariants of OnomaDict @821c601 (ranges, frozen formulas, CIELAB, layout)
  ② EN-layer rules (rhythm axes -> x13–x16 reproducible, D2 override range, D8 null gate)
  ③ non-destructiveness (protected existing files unchanged vs. git HEAD)

Usage: python tools/en_extension/validate_en.py [EN_JSON] [EN_CSV]   (read-only; exit 0 = pass)
"""
import csv
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from en_common import (ROOT, JP_CSV_COLS, TEMP_ORD, HZ_RANGE, RE_RANGE, INT09_JSON,  # noqa: E402
                       freq_norm, reynolds_norm, hex_to_lab)
from en_rhythm import analyse, project_d, TEMPLATES, OVERRIDE_RANGE, REDUP_TEMPLATES  # noqa: E402
from build_en import EN_CSV_COLS  # noqa: E402
from ingest_norms import load_registry, gate  # noqa: E402

EN_JSON = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "data/en/onomatopoeia_dictionary_en.json"
EN_CSV = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "data/en/onomatopoeia_dictionary_en.csv"
LEXICON = ROOT / "data/en/lexicon/en_lexicon_v1.csv"
PROTECTED = [
    "data/onomatopoeia_dictionary.json", "data/onomatopoeia_dictionary.csv",
    "data/onomatopoeia_dictionary_compact.json", "data/onomatopoeia_dictionary_compact.csv",
    "data/onomatopoeia_dictionary_enriched.json", "data/SCHEMA.md",
    "src/csv_to_json.py", "src/onomato_synth.py", "sync_to_onomadict.py",
    "README.md", "METHODOLOGY.md", "REFERENCES.md", "LICENSE", ".gitignore",
]
PROTECTED_DIRS = ["data/jp", "data/kr", "data/af", "data/troje_gait", "src", "docs"]
ENTRY_TYPES = {"MANNER_VERB", "PHONESTHEMIC_WORD", "ONOMATOPOEIA", "ABLAUT_REDUP", "RHYME_REDUP",
               "FREQUENTATIVE"}
IMAGE_SCHEMAS = {"FORCE", "CONTACT", "PATH", "CYCLE", "SURFACE", "CONTAINMENT", "BALANCE",
                 "VERTICALITY", "LINK"}
STATUS = {"verified", "mismatch", "candidate_unverified", "imitative_no_pie", "lookup_pending",
          "not_applicable"}
ENTRY_TYPE_TEMPLATE = {"ABLAUT_REDUP": {"ABLAUT_REDUP"}, "RHYME_REDUP": {"RHYME_REDUP"},
                       "FREQUENTATIVE": {"FREQUENTATIVE"}}

fails, passes = [], 0


def check(cond, msg):
    global passes
    if cond:
        passes += 1
    else:
        fails.append(msg)


def get(e, path):
    return e[path[0]][path[1]]


def flat(e):
    ef, ac, ex, ph = e["effort"], e["acoustic"], e["extended"], e["phrasing"]
    return {"x1": ef["weight"], "x2": ef["time"], "x3": ef["space"], "x4": ef["flow"],
            "x5": ac["hardness"], "x6": ac["moisture"], "x7_hz": ac["freq_hz"], "x7_norm": ac["freq_norm"],
            "x8": ac["decay"], "x9_re": ex["reynolds"], "x9_norm": ex["reynolds_norm"], "x10": ex["boyle"],
            "x11": ex["temp_code"], "x11_ord": ex["temp_ord"], "x12": ex["color_hex"],
            "L": ex["lab"][0], "a": ex["lab"][1], "b": ex["lab"][2],
            "x13_accent": ph["accent"], "x14_contour": ph["contour"], "x15_meter": ph["meter"],
            "x16_regularity": ph["regularity"]}


def same(cv, v):
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        try:
            return float(cv) == float(v)
        except ValueError:
            return False
    return cv == v


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    en = json.load(open(EN_JSON, encoding="utf-8"))
    jp = json.load(open(ROOT / "data/jp/onomatopoeia_dictionary_jp.json", encoding="utf-8"))
    kr = json.load(open(ROOT / "data/kr/onomatopoeia_dictionary_kr.json", encoding="utf-8"))
    jp_words, kr_words = {e["word"] for e in jp}, {e["word"] for e in kr}
    jp_morph = {e["morph_type"] for e in jp} | {e.get("morph_type") for e in kr}
    jp_top = list(jp[0].keys())
    with open(LEXICON, encoding="utf-8", newline="") as f:
        lexicon = {r["word"]: r for r in csv.DictReader(f)}
    registry = load_registry()

    # ---------- ① layout ----------
    raw = EN_CSV.read_bytes()
    check(not raw.startswith(b"\xef\xbb\xbf"), "CSV must be UTF-8 without BOM (= data/jp, data/kr)")
    check(b"\r\n" not in raw, "CSV must use LF line endings")
    with open(ROOT / "data/jp/onomatopoeia_dictionary_jp.csv", encoding="utf-8", newline="") as f:
        jp_header = next(csv.reader(f))
    with open(EN_CSV, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    header = list(rows[0].keys())
    check(jp_header == JP_CSV_COLS, "en_common.JP_CSV_COLS out of sync with data/jp CSV header")
    check(header[:36] == jp_header, "CSV columns 1-36 must equal data/jp CSV header (order incl.)")
    check(header[36:] == EN_CSV_COLS, "CSV columns 37+ must equal build_en.EN_CSV_COLS")
    check(all(c in ("language", "lang_code") or c.startswith("en_") for c in header[36:]),
          "extension columns must be language/lang_code/en_*")
    check(len(rows) == len(en) == len(lexicon), "lexicon / JSON / CSV entry counts differ")
    check(len({e["word"] for e in en}) == len(en), "duplicate EN headwords")

    for e, r in zip(en, rows):
        w = e["word"]
        f_ = flat(e)
        # ---------- ① shared hub ----------
        check([k for k in e if k in jp_top] == jp_top, f"{w}: JP-full keys missing or out of order")
        check(e["language"] == "EN" and e["lang_code"] == "en", f"{w}: language/lang_code")
        check(w not in jp_words and w not in kr_words, f"{w}: headword collides with JP/KR")
        for path, col in INT09_JSON.items():
            v = get(e, path)
            check(isinstance(v, int) and not isinstance(v, bool) and 0 <= v <= 9, f"{w}: {col} must be int 0-9")
        check(HZ_RANGE[0] <= f_["x7_hz"] <= HZ_RANGE[1], f"{w}: x7_hz out of range")
        check(RE_RANGE[0] <= f_["x9_re"] <= RE_RANGE[1], f"{w}: x9_re out of range")
        check(abs(freq_norm(f_["x7_hz"]) - f_["x7_norm"]) < 0.011, f"{w}: x7_norm != frozen formula")
        check(abs(reynolds_norm(f_["x9_re"]) - f_["x9_norm"]) < 0.011, f"{w}: x9_norm != frozen formula")
        check(TEMP_ORD.get(f_["x11"]) == f_["x11_ord"], f"{w}: x11/x11_ord mapping")
        check(isinstance(f_["x12"], str) and len(f_["x12"]) == 7 and f_["x12"][0] == "#", f"{w}: x12 hex")
        lab = hex_to_lab(f_["x12"])
        check(all(abs(p - q) <= 0.25 for p, q in zip(lab, (f_["L"], f_["a"], f_["b"]))),
              f"{w}: CIELAB != sRGB(D65) of x12")
        for k, v in f_.items():
            check(same(r[k], v), f"{w}: CSV {k}={r[k]} != JSON {v}")
        check(r["ipa_clean"] == e["ipa"] and r["morph_type"] == e["morph_type"], f"{w}: ipa/morph_type CSV/JSON")
        # ---------- ② EN layer ----------
        x, rh = e["en"], e["en"]["rhythm"]
        lx = lexicon.get(w)
        check(lx is not None, f"{w}: not in lexicon")
        check(x["entry_type"] in ENTRY_TYPES, f"{w}: entry_type vocabulary")
        check(set(x["image_schema"]) <= IMAGE_SCHEMAS, f"{w}: image_schema vocabulary")
        check(x["pie_status"] in STATUS and x["verbnet_status"] in STATUS, f"{w}: status vocabulary")
        check(e["morph_type"] not in jp_morph, f"{w}: EN morph_type must not reuse JP/KR codes")
        check(e["morph_type"] == TEMPLATES[rh["rhythm_template"]][0], f"{w}: morph_type != rhythm template")
        allowed = ENTRY_TYPE_TEMPLATE.get(x["entry_type"])
        check(allowed is None or rh["rhythm_template"] in allowed,
              f"{w}: entry_type {x['entry_type']} vs rhythm {rh['rhythm_template']}")
        # rhythm axes reproducible from the lexicon transcription
        if lx:
            re_rh = analyse(lx["orth_parts"], lx["arpabet"])
            re_rh["regularity_override"] = rh["regularity_override"]
            check({k: v for k, v in re_rh.items()} == rh, f"{w}: rhythm axes not reproducible from lexicon")
        d = project_d(rh)[:4]
        ph = e["phrasing"]
        check(list(d) == [ph["accent"], ph["contour"], ph["meter"], ph["regularity"]],
              f"{w}: x13–x16 not reproducible from EN rhythm axes")
        check(sum(int(c) for c in rh["stress_pattern"] if c.isdigit()) >= 1 and
              rh["syllables"] == sum(c.isdigit() for c in rh["stress_pattern"]), f"{w}: stress/syllables")
        # D2
        ov = rh["regularity_override"]
        if ov:
            check(OVERRIDE_RANGE[0] <= ov["value"] <= OVERRIDE_RANGE[1] and ov["reason"],
                  f"{w}: D2 override must be 6-8 with reason")
            check("EN_X16_OVERRIDE" in e["flags"], f"{w}: override flag missing")
        else:
            check("EN_X16_OVERRIDE" not in e["flags"], f"{w}: stray override flag")
            if rh["rhythm_template"] in REDUP_TEMPLATES:
                check(ph["regularity"] == 1, f"{w}: D2 principle: reduplication x16 must be 1")
        # D8: external norm values only through the license gate
        for slot_name, target in (("iconicity", "iconicity"), ("sensory_norms", "sensory_norms")):
            s = x[slot_name]
            src = next((v for v in registry.values() if v["target"] == target), None)
            ok_gate = src is not None and gate(src)[0]
            vals = [v for k, v in s.items() if k not in ("source", "license", "license_status")]
            if not ok_gate:
                check(all(v is None for v in vals), f"{w}: D8 {slot_name} must be null until license verified")
            check("license_status" in s, f"{w}: {slot_name} slot missing license_status")
        check((x["iconicity_score"] is None) == (x["iconicity"]["score"] is None), f"{w}: iconicity alias")
        check(x["iconicity_score"] is None or 1 <= x["iconicity_score"] <= 7, f"{w}: iconicity 1-7")
        check(all(b["word"] in jp_words for b in x["ja_bridge"]) and len(x["ja_bridge"]) == 3, f"{w}: ja_bridge")
        check(all(b["word"] in kr_words for b in x["kr_bridge"]) and len(x["kr_bridge"]) == 3, f"{w}: kr_bridge")
        check("EN_V1_PRIOR" in e["flags"], f"{w}: EN_V1_PRIOR flag missing")

    # ---------- ③ non-destructive ----------
    for p in PROTECTED:
        rc = subprocess.run(["git", "-C", str(ROOT), "diff", "--quiet", "HEAD", "--", p],
                            capture_output=True).returncode
        check(rc == 0, f"PROTECTED FILE MODIFIED: {p}" if rc == 1 else f"git check failed: {p}")
    for d in PROTECTED_DIRS:
        st = subprocess.run(["git", "-C", str(ROOT), "status", "--porcelain", "--", d],
                            capture_output=True, text=True).stdout.splitlines()
        tracked = [l for l in st if not l.startswith("??")]
        untracked = [l for l in st if l.startswith("??") and "design_english_extension.md" not in l]
        check(not tracked, f"tracked files modified under {d}: {tracked}")
        check(not untracked, f"unexpected new files under {d}: {untracked}")

    print(f"checks passed: {passes}, failed: {len(fails)}")
    for m in fails:
        print("  FAIL:", m)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
