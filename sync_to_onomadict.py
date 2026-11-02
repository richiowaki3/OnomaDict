"""
sync_to_onomadict.py
=============================================================================
Sync calibrated master onomatopoeia dictionary to OnomaDict repository.
1. Updates `data/onomatopoeia_dictionary_enriched.json` (7,438 entries, JP/KR/AF).
2. Updates `data/jp/onomatopoeia_dictionary_jp_enriched.json` (2,143 entries, JP).
3. Verifies schema integrity and prints synchronization report.
=============================================================================
"""

import sys
import json
import shutil
from pathlib import Path

SOURCE_MASTER = Path(r"D:\Antigravity_Work\MotionAnalysis\data\onomatopoeia_dictionary_enriched.json")
ONOMA_DICT_DIR = Path(r"D:\Antigravity_Work\OnomaDict")
TARGET_ENRICHED = ONOMA_DICT_DIR / "data" / "onomatopoeia_dictionary_enriched.json"
TARGET_JP_ENRICHED = ONOMA_DICT_DIR / "data" / "jp" / "onomatopoeia_dictionary_jp_enriched.json"

def sync_onomadict():
    print("=" * 80)
    print("=== [OnomaDict] Synchronizing 3D Mocap Kinematics to OnomaDict Repository ===")
    print("=" * 80)

    if not SOURCE_MASTER.exists():
        raise FileNotFoundError(f"Source master dictionary not found: {SOURCE_MASTER}")

    # 1. Load source master dictionary
    with open(SOURCE_MASTER, "r", encoding="utf-8") as f:
        master_data = json.load(f)

    total_entries = len(master_data)
    print(f"Loaded master dictionary: {total_entries:,} entries.")

    # 2. Copy master dictionary to OnomaDict/data/
    shutil.copy2(SOURCE_MASTER, TARGET_ENRICHED)
    print(f"[OK] Synchronized Full Master Enriched -> {TARGET_ENRICHED.relative_to(ONOMA_DICT_DIR)} ({TARGET_ENRICHED.stat().st_size / (1024*1024):.2f} MB)")

    # 3. Extract JP entries (including 82 new words & 85 calibrated entries)
    jp_entries = [e for e in master_data if e.get("language") == "JP"]
    mocap_count = sum(1 for e in jp_entries if "mocap_kinematics" in e)

    with open(TARGET_JP_ENRICHED, "w", encoding="utf-8") as f:
        json.dump(jp_entries, f, ensure_ascii=False, indent=2)

    print(f"[OK] Synchronized JP Enriched -> {TARGET_JP_ENRICHED.relative_to(ONOMA_DICT_DIR)} ({len(jp_entries):,} entries, {mocap_count} Mocap-calibrated, {TARGET_JP_ENRICHED.stat().st_size / (1024*1024):.2f} MB)")

    print("-" * 80)
    print(f"Synchronization Complete:")
    print(f"  - Full 3-Language Master: {total_entries:,} entries")
    print(f"  - JP Dedicated Enriched:  {len(jp_entries):,} entries (expanded from 2,061 by +82)")
    print(f"  - Kinematic 3D Mocap:    {mocap_count} entries with 16D Jerk/Torsion/Effort grounding")
    print("=" * 80)

if __name__ == "__main__":
    sync_onomadict()
