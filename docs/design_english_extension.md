# 英語辞書 設計書（4 番目の言語別辞書 EN, `en-1.0`）

> ステータス: **方針確定・v1 実装済み（未コミット）**。既存データと既存スクリプトは一切変更していない。
> 基準リポジトリ: `richiowaki3/OnomaDict` @ `821c601`（v4.0, 2026-11）。D0 で決定。
> 更新日: 2026-12-11（en-ext-0.1 プロトタイプ → en-1.0）

英語は日本語・韓国語・アフリカ諸語と表現の仕組みが根本的に異なる。日本語は動詞とオノマトペを分離するが、英語は様態を動詞の中に埋め込み、子音クラスタの音象徴や語源上の身体動作で質感を表す。そこで英語を、日本語の派生ではなく **OnomaDict の 4 番目の独立した言語別辞書**として定義する。下層の共通軸（物理・身体・音響・感覚の座標系）だけを他言語と共有し、言語固有の仕組みは英語専用の軸として新しく定義する。

---

## 0. 要点

1. **2 層構造**（§2）
   - **① 共通軸（下層ハブ）**: Category A〜C（`x1`〜`x12`）と CIELAB。`821c601` の定義をそのまま使い、変更しない。
   - **② 英語独自の新機軸（上層）**: 語彙・意味構造軸、音象徴・類像性軸、英語リズム軸。英語リズム軸から Category D（`x13`〜`x16`）へ、英語専用の規則で写像する。日本語の `morph_type`・促音・長音・東京式アクセントの規則は**一切使わない**。
2. **D2 決定**: 母音交代反復（*tick-tock*, *ping-pong*, *flip-flop*, *zigzag*）の `x16_regularity` は原則 **1（規則的）**。意味として乱雑さを持つ語（*mish-mash*, *pitter-patter*, *helter-skelter*）は、語彙表の `regularity_override` で **6〜8** に上書きできる。上書きには理由の記入と `EN_X16_OVERRIDE` フラグを必須とし、検証で強制する。
3. **D8 決定**: Winter et al. (2024) と NoRaRe の実測値は、ライセンス台帳（`data/en/norms/license_registry.json`）でライセンスの確認が済むまで**公開データに含めない**。値は null のまま、取込状態を表す枠だけを持つ。台帳のフラグを更新して元データを置けば、コードを変えずに値が入る。
4. **実装**: `tools/en_extension/` に 7 モジュール（980 行）を置いた。24 語の英語辞書（Full JSON/CSV）を生成し、**1,601 項目の検証をすべて通過**した。注入した故障（D2 違反・D8 漏洩・上書き値の範囲外・凍結式の改ざん）はすべて検出した。
5. **非破壊**: 保護対象 14 ファイルと 6 ディレクトリが HEAD から無変更であることを `git diff` で確認した。新規ファイルは `data/en/`・`tools/en_extension/`・本書だけ。

---

## 1. Step 1 調査サマリー（現行仕様の実測）

### 1.1 リポジトリの実体

| 項目 | 実測値 |
| :-- | :-- |
| HEAD | `821c601` "docs: comprehensive technical update for v4.0…" |
| 総エントリ（マスター） | 7,438（JP 2,143 / KR 5,050 / AF 245） |
| `data/onomatopoeia_dictionary.json` / `.csv` | **2,061** 語（JP） |
| ライセンス | CC BY 4.0（`LICENSE`。UniDic アクセントについての注記あり） |
| `src/` | `csv_to_json.py`（72 行）と `onomato_synth.py`（207 行）の **2 ファイルのみ** |
| その他 | `sync_to_onomadict.py`（ローカルの `D:\Antigravity_Work\...` から上書きコピーする同期スクリプト） |

### 1.2 ファイル別スキーマ（実測）

既存ファイルには **3 系統の形式が混在**している。英語拡張はこのうち **JP-full 形式**に合わせる（理由は §2・§4）。

| ファイル | 形式 | 主なキー／列（順序どおり） |
| :-- | :-- | :-- |
| `data/onomatopoeia_dictionary.json` | 入れ子・日本語ラベル | `word, meaning, category, domain, polarity, intensity, tone, morphology, ipa, effort{weight,time,space,flow}, acoustic{hardness,moisture,freq_hz,freq_norm,decay}, extended{reynolds,reynolds_norm,boyle,temp_code,temp_ord,color_hex,lab[3]}, phrasing{accent,contour,meter,regularity}, rationale, morph_type`（`flags` と `ipa_original` は**ない**） |
| `data/onomatopoeia_dictionary.csv` | フラット 36 列、**BOM なし**、LF | `word, meaning, category, domain, polarity, intensity, tone, morphology, ipa_original, ipa_clean, ipa_changed, x1…x6, x7_hz, x7_norm, x8, x9_re, x9_norm, x10, x11, x11_ord, x12, L, a, b, rationale, flags, x13_accent, x14_contour, x15_meter, x16_regularity, morph_type` |
| `data/jp/onomatopoeia_dictionary_jp.json` | 入れ子・英語ラベル | `word, pronunciation_romaji, meaning_en, category, domain, polarity, intensity, tone, morphology, stem_origin, ipa, effort{…}, acoustic{…}, extended{…}, phrasing{…}, rationale, morph_type` |
| `data/jp|kr/…_XX.csv` | フラット 36 列、BOM なし | `word, pronunciation_romaji, meaning_en, category, domain, polarity, intensity, tone, morphology, stem_origin, ipa_clean, x1…x16系, rationale, flags, x13_accent…x16_regularity, morph_type` |
| `data/kr/…_kr.json` | **フラット**（CSV と同じキー）、数値型 | KR だけ入れ子ではない |
| `data/af/…_af.json/.csv` | フラット、**値がすべて文字列**、**0–1 スケール** | `word, language, lang_code, category, domain, meaning_en, pronunciation, morph_type, x1…` |
| `data/onomatopoeia_dictionary_enriched.json` | 入れ子＋`language`/`lang_code`/`seed_word`/`delta_modifiers`/`measured_*`/`mocap_kinematics`… | JP/KR/AF の統合版 |
| `*_compact1.json` | フラット、**値は文字列**、ビットマスク | `cat_bit, dom_bit, pol_code, int_bit, tone_code, morph_bit, stem_bit` |
| `*_compact2.json` | `{compression_spec, seeds_master, words_mapping}` | `base_vector{x1_sharpness, x2_mass, x3_velocity, x8_luminance, x11_hardness}`（**正準 16 軸とは別の命名体系**） |

### 1.3 実データで検証した計算定義（凍結仕様）

ルート CSV の 2,061 行すべてについて、以下の式を逆算して確認した。

| 定義 | 式 | 一致率 |
| :-- | :-- | :-- |
| `x7_norm` | `round(9·(log10 Hz − 2)/(log10 3500 − 2), 2)`、Hz ∈ [100, 3500] | 1,295 個の異なる値ですべて一致 |
| `x9_norm` | `round(9·(log10 Re − 2)/(log10 20000 − 2), 2)`、Re ∈ [100, 20000] | すべて一致 |
| `x11`→`x11_ord` | `ccc0, cc1, c2, mc3, "0"4, mh5, h6, hh7, hhh8` | 9/9 コードが一致 |
| `L,a,b` | sRGB(`x12`) → XYZ(D65) → CIELAB、小数 1 桁 | 2,043/2,061 行が ±0.25 以内。外れる 18 行は `generated_v1_*`（モデル導出の暫定色、L>100 を含む） |
| 整数軸 | `x1–x6, x8, x10, x13–x16` は 0–9 の int（JP/KR） | — |
| `-0.0` | 灰色 `#808080` → `[53.6, -0.0, 0.0]` | 既存データもこの表記 |

Category A（`x1–x4`）の凍結は `docs/report_from_effort_AI.md` §0 に明記されている。`x2` は「時間への態度」であり、音の持続時間とは切り離して `x8` に分離する定義になっている。

### 1.4 ブリーフ前提と実リポジトリの差異（重要）

| ブリーフの記述 | GitHub HEAD の実態 | 備考 |
| :-- | :-- | :-- |
| 既存 764 語 | **2,061 語**（ルート）、マスター 7,438 | 764 語版は `82b1eac`（v2 期）の状態 |
| CSV は UTF-8 BOM・36 列 | **BOM なし**・36 列（列構成も別） | BOM 付き 36 列の 764 語 CSV は **ローカルの `claude_woek/onoma/onomatopoeia_dictionary.csv`** にある（`x13_status, tau, d_source, generated, ud_atype, ud_kana, ud_mora, accent_class, accent_default, accent_variant, accent_src` を含む） |
| `generated` フラグ | GitHub 版は `flags` 列の文字列 `generated_v1_b1; 色はモデル導出の暫定値`（56 語） | ローカル 764 語版は `generated` 列（True/False） |
| UniDic 東京式 `accent` 層 | GitHub のどの版の JSON/CSV にも**ない**（`LICENSE` の注記のみ） | ローカル 764 語 CSV にだけ存在 |
| `src/` の音素サブ辞書・PCA・D 軸較正・バリデーション | **存在しない**（git 全履歴でも `src/` は 2 ファイルのみ） | 手法は `METHODOLOGY.md` §5 に記述があるだけ |

**本設計は GitHub HEAD を正とする（D0、2026-12-11 決定済み）。** ローカル 764 語版の accent 層は、英語リズム軸（§5.3）を設計する際の参照モデルとしてだけ使った（日本語の規則は流用しない）。

### 1.5 既存データで見つかった不整合（今回は修正しない。報告のみ）

1. **`src/csv_to_json.py` を実行するとルート JSON が壊れる。** このスクリプトは `ipa_original, ipa_clean, ipa_changed, flags` を出力し、`meaning, category, domain, polarity, intensity, tone, morphology` を出力しない。実行すると、現行の `data/onomatopoeia_dictionary.json`（`meaning` などを含み `ipa_original` を含まない）とは別スキーマで**上書き**される。英語拡張のパイプラインはこのスクリプトを一切呼ばない。
2. **AF はスケールが異なる。** `x1–x10` が 0–1 の文字列で、`x7_hz=4000`（範囲 100–3500 外）、`x7_norm=0.333` など。マスター側では整数に丸められて 0–1 の値が 0/1 に潰れている（例: `tititi` effort `[0,1,0,0]`）。
3. **`compact2` の軸名が正準 16 軸と衝突している**（`x1_sharpness`, `x2_mass`, `x8_luminance`, `x11_hardness`）。正準では x1=Weight、x8=Decay、x11=Temperature。
4. **ビット定義が README と SCHEMA で食い違う。** `stem_bit` は README が 4=Adjective・8=Noun、SCHEMA が 4=Noun・8=Adjective。`morph_bit` の 8 も README が "-ri Ending"、SCHEMA が "State-Change -ri / Single" と表記が異なる。
5. `data/jp/onomatopoeia_dictionary_jp.json` では `category / domain / intensity / tone / morphology / polarity` が全 2,061 語で同じ値（それぞれ `Psychomime`, `Other`, `Unvoiced (Light)`, `Neutral`, `Single/Other`, `Neutral`）になっており、事実上プレースホルダーである。
6. マスター enriched のうち **82 エントリ**（mocap 系の 74＋8）には `extended` と `phrasing` がない。
7. KR の JSON だけがフラット形式。

→ 英語拡張は**どれにも依存しない独立ファイル**とし、統合はローダー側で行う（§3）。

### 1.6 英語拡張での注意点・制約

- **言語構造の差**: 日本語は「動詞＋オノマトペ」を分離して表すが、英語では様態が動詞に埋め込まれる（*slither* ＝ 滑るように＋にょろにょろ）。英語の 1 語は、日本語の Base Action（`verb_context_realization`）と残差（`residual_dynamics_delta`）の両方を同時に含む。そこで、意味（VerbNet）由来の寄与と音象徴（フォノエステーム）由来の寄与を `en.derivation.effort_contrib` に**分けて記録**する。
- **`int_bit` と `tone_code` の英語での再解釈が必要**: 英語に清濁・半濁の三分法はない。KR の「平音・激音・濃音」の三分法と同じく、英語独自に定義する（§4.3）。
- **`pronunciation_romaji` 列**: 列互換のため残すが、英語では綴りをそのまま入れる。発音は `en.prosody.arpabet` と `ipa` が担う。
- **語の衝突**: 英語の見出し語が JP の見出し語（ひらがな・カタカナ）と衝突しないことを検証項目に含めた。統合時のキーは `(language, word)` とする。
- **en-1.0 での変更**: en-ext-0.1 では D 軸のプライオルを日本語の `morph_type` からの類推で決めていたが、これを廃止した。英語独自のリズム軸から決める（§5.3）。
- **Category A の凍結**: 軸の意味とスケールは変えない。英語版で追加するのは「推定ルール」だけである。

---

## 2. アーキテクチャ：2 層構造

```
 ┌──────────────────────── ② 英語独自の新機軸（EN 層：en ブロック / en_* 列）────────────────────────┐
 │ 語彙・意味構造軸            音象徴・類像性軸                    英語リズム軸                         │
 │  entry_type                  phonestheme_onset / _coda             stress_pattern（強勢拍の脚）        │
 │  verbnet_class/_predicates   units_used（サブ辞書の単位）          rhythm_template（音節構造）         │
 │  pie_root / pie_action       iconicity_score ［D8: null の枠］      redup_type / ablaut_pattern         │
 │  image_schema                sensory_modality / sensory_norms ［D8］ suffix（-er/-le）・coda_class      │
 └────────┬──────────────────────────────┬──────────────────────────────────┬─────────────────────────┘
          │ §5.1 写像 A                  │ §5.2 写像 B/C                    │ §5.3 写像 D（英語専用規則）
 ┌────────▼──────────────────────────────▼──────────────────────────────────▼─────────────────────────┐
 │ ① 共通軸（下層ハブ・全言語共通・凍結）  A: x1–x4  B: x5–x8  C: x9–x12 + L,a,b                      │
 │                                          D: x13–x16（出力の座標系は共通。写像規則は言語ごとに独立）│
 └──────────── JP / KR と同一空間で比較（ja_bridge / kr_bridge）。AF はスケールが異なるため保留 ────────┘
```

- **共通軸の範囲**: A〜C と CIELAB の定義（範囲・型・凍結式）は `821c601` と同一である（§1.3 の式はすべて検証で強制する）。D（`x13`〜`x16`）は、出力の座標系（0–9 の整数、軸の意味）は共通だが、**どの言語の何から値を決めるかは言語ごとに独立**とする。英語は英語リズム軸だけから決める。
- **他言語との比較**: 言語間の近傍探索（`ja_bridge`, `kr_bridge`）は共通軸 A〜C（`x1`〜`x9`）だけで行う。D は言語固有の規則で決まるので距離計算から外す。重みは `onoma/onoma_analyzer_v6.py` の `DIST_AXES` から `x16` を除いたもの。
- **共通スキーマへの載せ方**: 共通のフィールド（`category`, `intensity`, `tone`, `morphology`, `morph_type`）は列互換のために埋めるが、値は**英語独自の定義**で決める（§4.3）。JP/KR の `morph_type` コードは再利用しない（検証で強制）。

---

## 3. ファイル配置（非破壊・独立）

```
data/en/                                       ← 4 番目の言語別辞書（新設）
├── onomatopoeia_dictionary_en.json            ← Full（共通スキーマ＋en ブロック）  ★生成物
├── onomatopoeia_dictionary_en.csv             ← Full（data/jp の 36 列＋追加 33 列）★生成物
├── lexicon/en_lexicon_v1.csv                  ← 語彙表（人手アノテーション・唯一の入力）
├── subdict/phonesthemes_en.v1.csv             ← フォノエステーム・サブ辞書（綴りで照合）
├── subdict/phoneme_classes_en.v1.csv          ← 音素クラスの既定値・母音クラス（ARPAbet）
├── norms/license_registry.json                ← D8 ライセンス台帳
├── norms/raw/                                 ← 外部評定データの元ファイル（.gitignore で除外）
├── sources/raw/verbnet/                       ← VerbNet XML（任意・.gitignore で除外）
└── .gitignore                                 ← 上記 raw/ だけを除外（ルートの .gitignore は変更しない）
tools/en_extension/                            ← src/ とは分離
├── en_common.py      ① 凍結定義（式・範囲・Lab）、JP/KR アダプタ、近傍探索
├── en_rhythm.py      ② 英語リズム軸の抽出、x13–x16 への写像
├── en_projection.py  ② → ① の写像（A: 意味・音象徴、B/C: サブ辞書）
├── ingest_norms.py   D8 ゲート（台帳でライセンスを確認したものだけ取り込む）
├── verbnet_check.py  任意: ローカルの VerbNet XML で候補クラスを照合
├── build_en.py       パイプライン本体（上記を順に実行して Full JSON/CSV を出力）
└── validate_en.py    検証（共通軸・英語層・非破壊）
```

実行手順:

```bash
python tools/en_extension/build_en.py      # → data/en/onomatopoeia_dictionary_en.{json,csv}
python tools/en_extension/validate_en.py   # → checks passed: 1601, failed: 0
```

統合は読み込み時に行う（マスター `onomatopoeia_dictionary_enriched.json` には追記しない。`sync_to_onomadict.py` が丸ごと上書きするため）。キーは `(language, word)` とする。

---

## 4. スキーマ

### 4.1 JSON（1 エントリ。実データ `crunch` を抜粋）

```jsonc
{
  // ── ① 共通スキーマ：data/jp Full JSON と同じキー・同じ順序・同じ型 ──
  "word": "crunch", "language": "EN", "lang_code": "en",
  "pronunciation_romaji": "crunch",            // 列互換のため綴りを流用
  "meaning_en": "to crush with a noisy grinding sound",
  "category": "Phenomime (Sound)", "domain": "Dynamics & Motion", "polarity": "Neutral",
  "intensity": "Unvoiced (Light)", "tone": "Dark Tone",
  "morphology": "Closed Monosyllable (stop/affricate coda)", "stem_origin": "Mimetic Pure Root",
  "ipa": "krʌntʃ",
  "effort":   {"weight": 7, "time": 7, "space": 7, "flow": 6},
  "acoustic": {"hardness": 2, "moisture": 2, "freq_hz": 693.0, "freq_norm": 4.9, "decay": 8},
  "extended": {"reynolds": 11489.1, "reynolds_norm": 8.06, "boyle": 7, "temp_code": "0",
               "temp_ord": 4, "color_hex": "#808080", "lab": [53.6, -0.0, 0.0]},
  "phrasing": {"accent": 2, "contour": 5, "meter": 0, "regularity": 0},
  "rationale": "EN units cr-+-unch+V:back_low; Effort from VerbNet[...]; D from EN rhythm IMPULSE_MONO ...",
  "flags": "EN_V1_PRIOR; 色はモデル導出の暫定値",
  "morph_type": "IMPULSE_MONO(単音節・閉鎖衝撃)",
  // ── ② 英語独自の新機軸 ──
  "en": {
    "schema_version": "en-1.0",
    // 語彙・意味構造軸
    "entry_type": "PHONESTHEMIC_WORD", "entry_tags": ["manner_verb", "sound_emission"],
    "verbnet_class": "sound_emission-43.2", "verbnet_predicates": ["emit_sound","contact","exert_force"],
    "verbnet_status": "candidate_unverified", "verbnet_classes_found": null,
    "pie_root": null, "pie_action": null, "pie_status": "imitative_no_pie",
    "image_schema": ["FORCE", "CONTACT"],
    // 音象徴・類像性軸
    "phonestheme_onset": "cr-", "phonestheme_coda": "-unch",
    "iconicity_score": null,
    "iconicity": {"score": null, "n": null, "source": "winter2024_iconicity", "license": null,
                  "license_status": "license_unverified"},                       // D8 の枠
    "sensory_modality": ["auditory", "haptic", "gustatory"],                     // 自前のアノテーション
    "sensory_norms": {"auditory": null, "gustatory": null, "haptic": null, "interoceptive": null,
                      "olfactory": null, "visual": null, "source": "norare_lancaster_sensorimotor",
                      "license": null, "license_status": "license_unverified"},   // D8 の枠
    // 英語リズム軸（x13–x16 の値の出所）
    "rhythm": {
      "stress_pattern": "1", "syllables": 1, "foot": "mono", "primary_stress_part": 0,
      "parts": [{"orth": "crunch", "arpabet": "K R AH1 N CH", "stress": "1", "onset": ["K","R"],
                 "nucleus": "AH", "vowel_length": "short", "coda": ["N","CH"],
                 "coda_class": "affricate", "suffix": null}],
      "rhythm_template": "IMPULSE_MONO", "rhythm_bit": 16, "redup_type": "none",
      "ablaut_pattern": null, "suffix": null, "iteration_count": 1, "iterative": false,
      "max_onset_cluster": 2, "regularity_override": null
    },
    // 言語間ブリッジ（共通軸 A〜C 上の近傍）
    "ja_bridge": [{"word": "じょきじょき", "distance": 2.464, "rank": 1}, ...],
    "kr_bridge": [{"word": "쾅쾅", "distance": ..., "rank": 1}, ...],
    "derivation": {"units_used": ["cr-","-unch","V:back_low"], "effort_base": 4.5,
                   "effort_contrib": {"verbnet": [...], "image_schema": [...], "phonestheme": [...]},
                   "source_weights": {...}, "d_trace": {"x13": [...], ...},
                   "status": "prior_pending_realaudio"}
  }
}
```

### 4.2 CSV

- 列 1–36: `data/jp/onomatopoeia_dictionary_jp.csv` のヘッダと**順序まで完全一致**（検証で強制）。
- 列 37–69: `language, lang_code` と `en_*` の 31 列（追加は計 33 列）。語彙・意味構造軸、音象徴・類像性軸、英語リズム軸、ブリッジの順に並ぶ（`build_en.EN_CSV_COLS`）。
- 形式: UTF-8 **BOM なし**・LF 改行（`data/jp`・`data/kr` と同じ）。リストは `|` 区切り。null は空文字。
- D8 の枠は `en_iconicity_score`（空）と `en_iconicity_license_status` / `en_sensory_norms_license_status` で表す。

### 4.3 共通フィールドの英語での定義

| フィールド | 英語辞書での決め方（日本語の規則は使わない） |
| :-- | :-- |
| `morph_type` | 英語リズムテンプレートのコード（`IMPULSE_MONO(単音節・閉鎖衝撃)` など 8 種、§5.3）。JP/KR のコードとは重ならない |
| `morphology` | テンプレートの英語ラベル（"Ablaut Reduplication", "Frequentative Suffix (-er/-le)" など） |
| `intensity` | 語頭音素が有声（阻害音・共鳴音・母音）なら `Voiced (Heavy)`、無声阻害音なら `Unvoiced (Light)` |
| `tone` | 強勢母音のクラス（Ohala の frequency code）。前舌・/æ/ なら Bright、後舌・低母音なら Dark、中舌・二重母音なら Neutral。母音交代語（前後で母音クラスが異なる）は Neutral |
| `domain` | VerbNet 述語に `motion` を含めば Dynamics & Motion。含まなければ `sensory_modality` の先頭要素から決める |
| `pronunciation_romaji` | 綴りをそのまま入れる。発音は `ipa` と `en.rhythm.parts[].arpabet` が担う |

### 4.4 英語独自軸の語彙

| 軸 | 値 |
| :-- | :-- |
| `entry_type` | `MANNER_VERB`, `PHONESTHEMIC_WORD`, `ONOMATOPOEIA`, `ABLAUT_REDUP`, `RHYME_REDUP`, `FREQUENTATIVE`（`*_REDUP` と `FREQUENTATIVE` は、検出されたリズムテンプレートとの一致を検証する） |
| `verbnet_predicates`（正規化した語彙） | `motion, manner, path_rel, contact, exert_force, emit_sound, emit_light, has_possession` |
| `pie_action` | `seize, strike, slide, shine, weave_to_and_fro, turn_bend` |
| `image_schema` | `FORCE, CONTACT, PATH, CYCLE, SURFACE, CONTAINMENT, BALANCE, VERTICALITY, LINK` |
| `*_status` | `verified, mismatch, candidate_unverified, imitative_no_pie, lookup_pending, not_applicable` |
| `rhythm_template` / `rhythm_bit` | `ABLAUT_REDUP`=1, `RHYME_REDUP`=2, `IDENT_REDUP`=4, `FREQUENTATIVE`=8, `IMPULSE_MONO`=16, `RESONANT_MONO`=32, `SUSTAINED_MONO`=64, `POLY_OTHER`=128（将来の英語版 compact1 で使うビットマスク） |
| `foot` | `mono, trochee, dactyl, iamb`。2 要素の反復語は `double_<最初の要素の脚>` |

---

## 5. 写像ルール

### 5.1 意味・音象徴 → Category A（`x1`–`x4`、凍結軸）

```
A_i = clip_0..9( round_half_up( 4.5 + Σ_src w_src · wmean_{k∈src}(Δ_k,i) ) )
w: verbnet 1.0 / image_schema 0.8 / pie 0.5 / phonestheme 0.7
```

- ソース内は平均（多くの述語が当てはまっても飽和しないように）。音象徴ソースの中では、フォノエステーム単位の重みを 2、音素クラスの既定値の重みを 1 とする。
- ソースごとの寄与は `en.derivation.effort_contrib` に保存する。意味由来（VerbNet・スキーマ・PIE）と音象徴由来を後から分けて分析できる。英語では Effort の出所が日本語（音象徴が主）と異なるためである。
- Δ 表（VerbNet 述語・イメージスキーマ・PIE 動作）は `en_projection.py` の `VN_PRED`・`IMAGE_SCHEMA`・`PIE_ACTION` に定義した。en-ext-0.1 の表に `turn_bend`（0, 0, −2, +1）を追加した。
- `x2` は「時間への態度」のみを表す。音の減衰は `x8` だけが担う（凍結定義のとおり）。

### 5.2 音象徴 → Category B/C（`x5`–`x12`）＋ CIELAB

1. 反復語は要素ごとに、それ以外は 1 語として扱う。単位の照合は次の順で行う。
   - **onset**: フォノエステームの綴り前方一致（最長一致: `spl-` > `sp-`）。一致しなければ、ARPAbet の最初の子音の音素クラス（`stop_voiceless` など 8 クラス）。
   - **coda**: 接尾辞を除いた語幹の綴り後方一致（`-oosh` > `-osh`）。一致しなければ、強勢音節の末尾子音の音素クラス。
   - **補正単位**: 接尾辞（`-er`/`-le`）と、強勢母音のクラス（`V:front_high` など 5 クラス）。
2. 絶対値を持つ単位は重み付き平均にする（フォノエステーム 2 : 既定値 1）。`x7_hz`・`x9_re` は**対数平均**にする（凍結の正規化式が対数なので、それに合わせる）。補正単位は、0–9 の軸には加算、Hz と Re には乗算で適用する。
3. Hz を [100, 3500]、Re を [100, 20000] にクリップする。`x7_norm`・`x9_norm`・`x11_ord`・Lab は**凍結式で算出**する。
4. 色がどの単位でも決まらなければ `#808080` とし、既存データと同じ文言「色はモデル導出の暫定値」をフラグに付ける。
5. サブ辞書の値は v1 時点では人手で置いたプライオルである。`gl-` は、共通軸上で日本語の光の語（きらきら: `x5`=9）と比較して `x5` を 6→9 に調整した。これは共通軸の較正であり、日本語の形態規則を持ち込むものではない。

### 5.3 英語リズム軸 → Category D（`x13`–`x16`）【英語独自の規則】

**英語リズム軸の抽出**（`en_rhythm.analyse`）。入力は ARPAbet（CMUdict 形式。反復語は ` - ` で要素に区切る）と綴りの要素（`tick|tock`）。

| 軸 | 定義 |
| :-- | :-- |
| `stress_pattern` | 要素ごとの強勢の数字列を `-` で連結（`1`, `10`, `1-1`, `20-10`） |
| `foot` | 強勢拍の脚：`mono`（単音節）/ `trochee`（強弱）/ `dactyl` / `iamb`（弱強）。反復語は `double_*` |
| `primary_stress_part` | 第 1 強勢がある要素の番号（*helter-skelter* は 1） |
| 音節構造 | 強勢音節の `coda_class`（stop / affricate / fricative / nasal / liquid / glide / open）、`vowel_length`、`max_onset_cluster` |
| `suffix` | 反復（frequentative）接尾辞。綴りと音韻の**両方**で判定する（`-er`＋`ER0` / `-le`＋`AH0 L`） |
| `redup_type` | 2 要素の比較：onset が同じで母音が異なれば `ablaut`（`ablaut_pattern` = `IH>AA` など）、onset が異なり rime が同じなら `rhyme`、完全に同じなら `ident` |
| `rhythm_template` | 判定の優先順は「反復語 → 接尾辞 → 単音節（coda の種類で `IMPULSE`/`RESONANT`/`SUSTAINED`）→ `POLY_OTHER`」 |

**写像規則**（`en_rhythm.project_d`。根拠は `d_trace` に記録する）

| 共通軸 | 英語の規則 |
| :-- | :-- |
| `x13` Accent（0 立ち上がりでピーク ↔ 9 遅れて衝撃） | 脚ごとの基準値 mono 2 / trochee・dactyl 3 / iamb 6、反復語 +1。**第 1 強勢が後ろの要素にある +2**。s＋子音 2 つの onset（*spl-*）の前置き +1。持続型の単音節 +1 |
| `x14` Contour（0 加速 ↔ 9 減速） | IMPULSE 5 / RESONANT 7（共鳴で減衰）/ SUSTAINED 6 / FREQUENTATIVE 6（強→弱）/ 反復語 5（等価な 2 拍）/ iamb 3（弱→強に向かって加速） |
| `x15` Meter（0 単発 ↔ 9 高密度の反復） | 単音節・多音節その他 0 / FREQUENTATIVE 6 / 反復語 5、接尾辞を伴えば +2（*pitter-patter*）、3 要素以上なら +1 |
| `x16` Regularity（0 規則的 ↔ 9 不規則） | **D2**: 反復語（ablaut / rhyme / ident）は **1**。FREQUENTATIVE は 3（反復するが揺らぎがある）。単発は 0。**例外は上書き**（語彙表の `regularity_override` に 6〜8 の値と理由を記入。`EN_X16_OVERRIDE` フラグ） |

v1 の上書き対象は、*mish-mash* 7（雑多な混合）、*pitter-patter* 6（散発的な軽い打音）、*helter-skelter* 8（無秩序な慌ただしさ）。上書きは語彙表の段階で入れる。将来は較正ステップ（TTS 音声の IOI の変動係数）でも同じ欄を更新できる。値は 6〜8 以外を受け付けず、理由がない上書きは build の時点でエラーになる。

**韻律情報の保持**: 英語の強勢情報はすべて `en.rhythm` に置き、共通の `x13` とは分ける。DSP 計測による連続値は、将来 `measured_16d`（マスターと同じ構造）に別途格納する。整数のプライオルは上書きしない（`derivation.status = "prior_pending_realaudio"`）。

### 5.4 言語間ブリッジ

- `ja_bridge`: `data/jp/onomatopoeia_dictionary_jp.json`（2,061 語）。`kr_bridge`: `data/kr/onomatopoeia_dictionary_kr.json`（5,050 語、フラット形式をアダプタで変換）。それぞれ上位 3 語を記録する。
- 距離は共通軸 `x1`–`x9` の重み付きユークリッド距離。共通軸上の値が完全に同じ語（KR の「〜거리다／〜거리며」のような活用形）は 1 語にまとめる。
- AF は 0–1 スケールの文字列で `x7_hz` が範囲外のため、ブリッジの対象外とした（§1.5-2。再スケールは別途判断）。

---

## 6. パイプラインと外部リソース

### 6.1 パイプライン（`build_en.py`）

| 段 | 処理 | 実装 |
| :-- | :-- | :-- |
| 1 | 語彙表の読み込み（見出し語の重複チェック） | `build_en.read_lexicon` |
| 2 | VerbNet の照合（`data/en/sources/raw/verbnet/*.xml` がある場合だけ） | `verbnet_check.py`。MEMBER に含まれれば `verified`、含まれなければ `mismatch` と実際のクラス一覧を出す |
| 3 | 英語リズム軸の抽出 → D | `en_rhythm.py` |
| 4 | サブ辞書の単位照合 → B/C、意味＋音象徴 → A | `en_projection.py` |
| 5 | 外部評定データの取り込み（D8 ゲート） | `ingest_norms.py` |
| 6 | JP/KR ブリッジ | `en_common.nearest` |
| 7 | Full JSON/CSV の出力 | `build_en.py` |
| 8 | 検証 | `validate_en.py` |

今後追加する段: 語彙の拡充（Winter 上位語 × VerbNet の motion/contact/emission 系クラス）、TTS＋既存 DSP による `measured_*` の付与、英語版 compact1（`rhythm_bit` を使う）。

### 6.2 D8 ライセンスゲート

`license_registry.json` の各ソースには `license`, `license_verified`, `compatible_with_cc_by_4`, `verified_by`, `verified_on`, `raw_path`, `columns`（列名の対応）, `target` を持たせる。取り込みの条件は **verified ＝ true、かつ compatible ＝ true、かつ元ファイルが存在する** こと。それ以外は値を null にし、`license_status` に理由（`license_unverified` / `license_incompatible_or_unknown` / `raw_file_missing` / `ingested`）を記録する。検証は「ゲートが閉じている間に値が入っていない」ことを強制する。ゲートを開いたときに値が入ることも、一時的な台帳とダミーデータで確認した（§7.3）。Lancaster 規範の列名（`*.mean`）は仮の値で、取得時に実際のファイルに合わせて台帳を直す。

### 6.3 参照リソースとライセンス整合性（CC BY 4.0 との関係）

方針: **(A) 同梱可**＝CC BY 4.0 と両立するライセンスで、帰属表示や NOTICE を付ければ派生値も含めて配布できる。**(B) 事実のみ**＝語根の形や基本的な語義など、著作権の対象にならない事実だけを、出典を明記したうえで人手で記録する（本文・解説の転載や機械的な大量抽出はしない）。**(C) 参照のみ**＝アノテーターが判断のために見るだけで、データには出典 ID だけを残す。

| リソース | 想定ライセンス（**取得時に一次情報で要確認**） | 区分 | 取り扱い |
| :-- | :-- | :-- | :-- |
| Winter, Lupyan, Perry, Dingemanse & Perlman (2024) iconicity ratings（OSF `qvw6u`） | **未確認**（検索で OSF 上のライセンスを確認できなかった） | 確認後に A/C | CC BY/CC0 なら平均評定値を同梱し論文を引用。不明・制限ありなら値は同梱せず、`src` のみ記録して利用者が取得する |
| NoRaRe CLDF（`concepticon/norare-cldf`, Zenodo） | CLDF データセットは CC BY 4.0 との記載あり。**内包される各規範データは個別ライセンス** | 規範ごとに A/C | 使う規範（例: Lancaster Sensorimotor Norms）ごとに確認して `LICENSES/` に記録 |
| VerbNet 3.x | VerbNet 3.0 License（3.X に適用）。目的を問わず使用・複製・改変・配布可。**すべての複製物に著作権表示と免責文が必要** | A | `data/en/LICENSES/VerbNet-3.0.txt` を同梱し README に NOTICE を書く。CC BY 4.0 と両立 |
| Unified Verb Index | Web インターフェース | C | 検索・確認用 |
| MetaNet (SpLU-2018) | 不明 | C | イメージスキーマの**概念名**（Johnson 1987, Lakoff 1987 由来）は著作物ではない。データは転載しない |
| Pokorny, *IEW* (1959) / UT Austin "Pokorny Master PIE Etyma" | 著作権あり（原典・Web 編纂物とも） | B | 語根の形と基本語義だけを記録。サイトの大量取得はしない |
| Etymonline | 著作権あり（利用規約は要確認） | B/C | 人手で参照。スクレイピングはしない |
| American Heritage Dictionary, Appendix I (Watkins) | 著作権あり | B | 語根の事実と頁の引用だけを記録 |
| Margo's Magical Letter Page | 個人サイト（権利留保と想定） | C | 教材的な一覧の参照だけ |
| "Common Phonesthemes" 一覧 | 出典が曖昧。Wikipedia なら CC BY-SA 4.0 | C | **SA 条項は CC BY 4.0 と両立しない**ため文章は転載しない。サブ辞書は一次文献（Bolinger 1950; Marchand 1969; Bergen 2004）から独自に構築する |
| CMUdict | BSD 系 | A | 強勢パターンに使う。NOTICE を同梱 |
| （代替案）Wikidata Lexemes | CC0 | A | 語源リンクをライセンス上クリーンに取れる候補 |
| （注意）Wiktionary | CC BY-SA | C | SA 条項のため転載しない |

補足: EU 圏ではデータベースに独自の保護権（sui generis）があるため、ライセンスが不明なデータベースの「実質的部分」を機械的に抽出しない。

---


---

## 7. 実装の検証結果

### 7.1 生成結果（24 語）

D 列の「※」は D2 の上書き。B は `x5 x6 x7_norm x8`、C は `x9_norm x10`。

| word | rhythm_template | 強勢・脚 | A (W T S F) | B | C | D (13 14 15 16) | ja_bridge 上位 3 |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| `crunch` | IMPULSE_MONO | `1` mono | 7 7 7 6 | 2 2 4.9 8 | 8.06 7 | 2 5 0 0 | じょきじょき, ごりごり, ぼりぼり |
| `slither` | FREQUENTATIVE | `10` trochee | 3 3 3 1 | 7 6 4.71 1 | 4.86 2 | 3 6 6 3 | ちやほや, りゆーん, ぽやぽや |
| `flicker` | FREQUENTATIVE | `10` trochee | 1 5 2 2 | 4 2 8.08 5 | 6.62 4 | 3 6 6 3 | ちゃらちゃら, さくさく, ひかひか |
| `glitter` | FREQUENTATIVE | `10` trochee | 0 5 2 0 | 6 1 8.41 4 | 5.99 3 | 3 6 6 3 | ちらちら, にこにこ, ちゃらちゃら |
| `tick-tock` | ABLAUT_REDUP | `1-1` double_mono | 4 5 4 4 | 1 1 7.25 9 | 6.75 4 | 3 5 5 1 | かち, かっちかち, かっちかっち |
| `grasp` | IMPULSE_MONO | `1` mono | 8 7 8 9 | 3 2 5.31 7 | 7.64 6 | 2 5 0 0 | ぎりぎり, ごしごし, びしびし |
| `flip-flop` | ABLAUT_REDUP | `1-1` double_mono | 4 5 3 4 | 5 2 7.25 6 | 6.95 4 | 3 5 5 1 | ぽきりぽきり, ぱかぱか, ぎっちらぎっちら |
| `splash` | SUSTAINED_MONO | `1` mono | 7 7 6 4 | 8 8 6.53 6 | 8.11 6 | 4 6 0 0 | ばしゃばしゃ, ちゃぶちゃぶ, びちゃびちゃ |
| `wobble` | FREQUENTATIVE | `10` trochee | 4 4 1 4 | 5 4 1.61 4 | 5.05 4 | 3 6 6 3 | うろうろ, ごぽごぽ, もこもこ |
| `thud` | IMPULSE_MONO | `1` mono | 7 7 6 5 | 5 4 0.35 8 | 5.87 6 | 2 5 0 0 | がったがた, ごくっごくっ, がたごと |
| `ping-pong` | ABLAUT_REDUP | `1-1` double_mono | 4 5 5 4 | 4 3 4.58 6 | 5.24 4 | 3 5 5 1 | かたこと, ことりことり, かっか |
| `mish-mash` | ABLAUT_REDUP | `1-1` double_mono | 5 5 5 6 | 6 5 5.82 4 | 6.37 4 | 3 5 5 **7※** | げーっ, ぎゅーっ, だーっ |
| `pitter-patter` | ABLAUT_REDUP | `10-10` double_trochee | 5 6 5 4 | 1 1 7.82 7 | 6.78 5 | 4 5 7 **6※** | かちゃかちゃ, かっちかっち, がちゃがちゃ |
| `helter-skelter` | RHYME_REDUP | `20-10` double_trochee | 4 4 4 4 | 4 3 7.84 4 | 7.31 4 | 6 5 7 **8※** | ちーちー, ちーん, ぱーん |
| `zigzag` | ABLAUT_REDUP | `1-2` double_mono | 5 5 5 3 | 5 4 6.2 6 | 7.33 5 | 3 5 5 1 | ばきばき, きっしり, ぎっちら |
| `bang` | RESONANT_MONO | `1` mono | 8 7 6 6 | 2 2 4.88 5 | 6.52 7 | 2 7 0 0 | がちんがちん, ごしごし, かんかん |
| `boom` | RESONANT_MONO | `1` mono | 7 6 5 5 | 4 4 0.33 4 | 5.73 7 | 2 7 0 0 | がたごと, がじがじ, ぐおんぐおん |
| `whoosh` | SUSTAINED_MONO | `1` mono | 4 6 6 2 | 7 3 5.95 3 | 8.57 3 | 3 6 0 0 | けばけば, ぎらぎら, しゃらしゃら |
| `sparkle` | FREQUENTATIVE | `10` trochee | 1 5 3 2 | 3 2 6.32 6 | 6.9 5 | 3 6 6 3 | さくさく, ちゃらちゃら, きこきこ |
| `crumple` | FREQUENTATIVE | `10` trochee | 7 6 6 7 | 3 3 3.05 6 | 6.58 7 | 3 6 6 3 | ぎぎ, ぐりぐり, がたり |
| `wriggle` | FREQUENTATIVE | `10` trochee | 4 4 1 4 | 5 4 3.76 3 | 5.89 5 | 3 6 6 3 | にゃごにゃご, ぼかぼか, もさもさ |
| `clatter` | FREQUENTATIVE | `10` trochee | 5 7 5 4 | 1 1 7.36 6 | 6.95 5 | 3 6 6 3 | かちゃかちゃ, がちゃがちゃ, かっちかっち |
| `slosh` | SUSTAINED_MONO | `1` mono | 4 5 4 4 | 8 9 2.52 3 | 5.69 3 | 3 6 0 0 | れろれろ, あぶあぶ, げろげろ |
| `flutter` | FREQUENTATIVE | `10` trochee | 3 5 2 3 | 5 2 6.41 4 | 6.78 4 | 3 6 6 3 | ぱかぱか, ぱーぱー, しゃかしゃか |

### 7.2 検証項目（`validate_en.py`：1,601 項目すべて通過）

- **① 共通軸**: CSV が BOM なし・LF であること。列 1–36 が `data/jp` のヘッダと一致すること。追加列が `language`/`lang_code`/`en_*` だけであること。JSON が JP Full のキーを同じ順序で持つこと。JP/KR の見出し語と衝突しないこと。整数軸が int で 0–9 に収まること。Hz と Re の範囲。`x7_norm`・`x9_norm` が凍結式と ±0.011 以内で一致すること。`x11`→`x11_ord` の対応。Lab が sRGB D65 から ±0.25 以内であること。CSV と JSON の全共通列が一致すること。
- **② 英語層**: 語彙（entry_type / image_schema / status）。`morph_type` が JP/KR のコードを再利用していないこと。`entry_type` とリズムテンプレートが整合すること。**リズム軸を語彙表から再計算して保存値と一致すること**。**`x13`–`x16` をリズム軸から再計算して一致すること**。D2（反復語は 1。上書きは 6〜8 で理由とフラグがあること）。D8（ゲートが閉じている間は値が null であること、枠に `license_status` があること）。ブリッジ（JP/KR に実在する語であること）。
- **③ 非破壊**: 保護対象 14 ファイル（ルート辞書 5 種・SCHEMA・src 2 本・sync・README/METHODOLOGY/REFERENCES/LICENSE・ルートの `.gitignore`）について `git diff --quiet HEAD` を確認する。`data/jp|kr|af|troje_gait`, `src`, `docs`（本書を除く）に追跡ファイルの変更も新規ファイルもないことを確認する。

### 7.3 ネガティブテスト

| 注入した故障 | 検出結果 |
| :-- | :-- |
| `tick-tock` の `x16`=8（上書きなし） | D2 違反、D の再計算との不一致、CSV/JSON の不一致を検出 |
| `crunch` の iconicity=4.2（ゲートは閉） | D8 漏洩を検出 |
| `mish-mash` の上書き値=5 | 6〜8 の範囲外、D の再計算との不一致を検出 |
| `thud` の `x7_norm`=3.0 | 凍結式との不一致、CSV/JSON の不一致を検出 |
| D8 ゲートを開く（一時的な台帳＋ダミーの CSV） | 台帳に登録した語は値が入り（`ingested`）、未登録の語は null、未確認のソースは `license_unverified` のまま |

### 7.4 所見

- 意味的に妥当な近傍: crunch→ごりごり／ぼりぼり、grasp→ぎりぎり、splash→ばしゃばしゃ／びちゃびちゃ、clatter・pitter-patter→かちゃかちゃ／がちゃがちゃ、bang→がちんがちん／かんかん、tick-tock→かち／かっちかち、ping-pong→かたこと、crumple→ぐりぐり。
- 弱い例: *slither*。en-ext-0.1 ではにょろにょろだったが、v1 で強勢音節の後の /ð/ を音素既定値として拾うようになり、B/C が流体寄りから離れた。ほかに *slosh*、*whoosh*、*wriggle*。どれも音素既定値とサブ辞書の人手プライオルに由来する。日英のアンカー対（約 100 組）による回帰較正で解消する見込み（§9 D3）。
- KR ブリッジは、KR 側の値のばらつきが小さいため意味的な一致が弱い（例: 多くの語が 쾅쾅 に寄る）。共通軸の比較はできるが、KR を較正の基準にはしない。
- リズム軸による D は英語の構造差を反映している: *helter-skelter* は第 1 強勢が後ろの要素にあるので `x13`=6（遅れて衝撃）、*bang*/*boom* は鼻音で共鳴するので `x14`=7（減衰）、*pitter-patter* は反復＋接尾辞で `x15`=7。

---

## 8. 非互換リスク

| # | リスク | 対策 |
| :-- | :-- | :-- |
| R1 | `src/csv_to_json.py` の誤実行によるルート JSON の破壊（§1.5-1） | 英語パイプラインから呼ばない |
| R2 | `sync_to_onomadict.py` によるマスターの上書き | 英語は `data/en/` で独立させ、ローダーで統合する |
| R3 | 英語の `intensity`/`tone`/`morph_type` を JP の意味で読むコード | `language` で分岐する。`morph_type` のコードが重ならないことを検証済み |
| R4 | 位置で読む CSV パーサ | 列 1–36 は互換。37 列目以降は追加のみ |
| R5 | 意味由来と音象徴由来の Effort の混在 | `effort_contrib` で分離して保存 |
| R6 | ライセンス未確認データの混入 | D8 ゲートで遮断し、検証で強制 |
| R7 | 語源・VerbNet の誤り | すべて `candidate_unverified` か `lookup_pending`。`verified` は照合（`verbnet_check.py` または人手）の後にだけ付ける |
| R8 | 英語の D と JP/KR の D を同じ尺度とみなした比較 | D は言語ごとに独立した規則で決まる。言語間の距離計算は A〜C のみで行う |

---

## 9. 決定事項と残課題

| ID | 論点 | 状態 |
| :-- | :-- | :-- |
| D0 | 基準データ | **決定**: GitHub `821c601`（2,061 / 7,438 語）。764 語版の accent 層の反映は別タスク |
| — | アーキテクチャ | **決定**: 2 層構造（共通軸 A〜C＋Lab は凍結・共有、英語独自の新機軸）。英語は 4 番目の独立した辞書（2026-12-11） |
| D1 | `intensity`/`tone`/`morphology`/`morph_type` の英語での定義 | **決定**: 英語独自の定義（§4.3）。日本語の規則は使わない |
| D2 | 母音交代反復の `x16` | **決定**: 原則 1。意味として乱雑な語は 6〜8 で上書き（理由・フラグ必須、検証で強制） |
| D8 | 外部評定データのライセンス | **決定**: 確認するまで null の枠だけを置く。台帳で確認してから流し込む（実装済み） |
| D3 | Category A のソース重みとサブ辞書の値 | 未決。日英アンカー約 100 組で回帰較正する案 |
| D4 | `x13`–`x16` は整数プライオルのまま | 実装済み（int）。連続値は将来 `measured_16d` に置く |
| D5 | ブリッジの距離 | 暫定で v6 の重み（`x16` 除く）。軸群ごとの標準化は v2 で検討 |
| D6 | 英語版 compact1 / compact2 | compact1 は `rhythm_bit` を定義済みで未出力。compact2 は軸名問題（§1.5-3）が解決するまで保留 |
| D7 | 統合の形 | ローダーで統合（R2） |
| D9 | 規模 | v1 は 24 語。次は約 300 語（様態・接触・発光発音のクラス＋アンカー対） |
| D10 | 既存データの不整合（§1.5） | 英語辞書とは別の PR で扱う。本作業では修正しない |
| 新 | Winter / NoRaRe のライセンス確認の担当者と期日 | 未定（台帳の `verified_by` / `verified_on` に記録する） |

---

## 10. 変更範囲（すべて新規）

```
docs/design_english_extension.md
data/en/.gitignore
data/en/lexicon/en_lexicon_v1.csv
data/en/subdict/phonesthemes_en.v1.csv
data/en/subdict/phoneme_classes_en.v1.csv
data/en/norms/license_registry.json
data/en/onomatopoeia_dictionary_en.json      (生成物, 24 entries)
data/en/onomatopoeia_dictionary_en.csv       (生成物, 69 列)
tools/en_extension/{en_common,en_rhythm,en_projection,ingest_norms,verbnet_check,build_en,validate_en}.py
```

en-ext-0.1 のプロトタイプ（`data/en/samples/`, `phonesthemes_en.v0.csv`, `build_en_sample.py`）は v1 に置き換えて削除した（いずれも未コミット）。既存の追跡ファイルへの変更は**なし**。

## 参考文献（本辞書で新たに参照するもの）

- Bergen, B. K. (2004). The psychological reality of phonaesthemes. *Language*, 80(2), 290–311.
- Bolinger, D. (1950). Rime, assonance, and morpheme analysis. *Word*, 6(2), 117–136.
- Johnson, M. (1987). *The Body in the Mind*. University of Chicago Press.
- Kipper, K., Korhonen, A., Ryant, N., & Palmer, M. (2008). A large-scale classification of English verbs. *Language Resources and Evaluation*, 42(1), 21–40.（VerbNet）
- Lakoff, G. (1987). *Women, Fire, and Dangerous Things*. University of Chicago Press.
- Marchand, H. (1969). *The Categories and Types of Present-Day English Word-Formation* (2nd ed.). Beck.
- Ohala, J. J. (1994). The frequency code underlies the sound-symbolic use of voice pitch. In *Sound Symbolism*, CUP.
- Pokorny, J. (1959). *Indogermanisches etymologisches Wörterbuch*. Francke.
- Tjuka, A., Forkel, R., & List, J.-M. (2022). Linking norms, ratings, and relations of words and concepts across multiple language varieties. *Behavior Research Methods*, 54. doi:10.3758/s13428-021-01650-1
- Watkins, C. (2011). *The American Heritage Dictionary of Indo-European Roots* (3rd ed.). Houghton Mifflin Harcourt.
- Winter, B., Lupyan, G., Perry, L. K., Dingemanse, M., & Perlman, M. (2024). Iconicity ratings for 14,000+ English words. *Behavior Research Methods*, 56, 1640–1655. Data: https://osf.io/qvw6u/

（Bergen, Bolinger, Marchand, Ohala, Kipper の書誌は一般的な引用情報に基づく。正式に掲載する前に原典と照合すること。）
