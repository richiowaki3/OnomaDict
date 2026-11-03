# Unexplored Onomatopoeia & Ideophone Dictionary (JP, KR, AF)

A multimodal, cross-lingual multidimensional vector dictionary of **Japanese (JP: 2,143 words / 1,066 seeds)**, **Korean (KR: 5,050 words / 2,985 seeds)**, and **African Ideophones (AF: 245 seed entries across 9 languages)**, formalized across physical acoustics, 3D motion kinematics, sensory perception, rhythm, accent, and sound-symbolic metadata.

**Scale**: **7,438 master entries** total, grounded with **4,122 empirical acoustic physics profiles** and **167 3D dancer motion-capture (Mocap) kinematic profiles**.

Designed as an empirical conversion hub across choreography, acoustic synthesis, computer graphics, motion design, robotics, and natural language processing.

> For theoretical methodology, references, and pipeline details, see [METHODOLOGY.md](METHODOLOGY.md).  
> For full bitmask and vector specifications, see [data/SCHEMA.md](data/SCHEMA.md).

---

## Multilingual Directory Structure

The Japanese (JP), Korean (KR), and African Ideophone (AF) dictionaries are organized into independent directories alongside the unified 3-language Master Enriched dataset (`data/onomatopoeia_dictionary_enriched.json`).

```
data/
├── onomatopoeia_dictionary_enriched.json        ← Master Multimodal Dictionary (7,438 entries: JP/KR/AF)
│
├── jp/  (Japanese Onomatopoeia Dictionary - 2,143 words)
│   ├── onomatopoeia_dictionary_jp_enriched.json ← 3D Mocap & Acoustic Enriched (2,143 entries: 167 Mocap, 2,061 DSP)
│   ├── onomatopoeia_dictionary_jp.csv           ← Full Version (2,061 entries)
│   ├── onomatopoeia_dictionary_jp.json          ← Full Version JSON (2,061 entries)
│   ├── onomatopoeia_dictionary_jp_compact.csv   ← Data-Compressed Version CSV (2,061 entries)
│   ├── onomatopoeia_dictionary_jp_compact1.json ← Data-Compressed Version JSON 1 (Numeric bitmasks, 2,061 entries)
│   └── onomatopoeia_dictionary_jp_compact2.json ← Data-Compressed Version JSON 2 (Seed Compression / 語根圧縮, 1,066 seeds)
│
├── kr/  (Korean Onomatopoeia Dictionary - 5,050 words)
│   ├── onomatopoeia_dictionary_kr_enriched.json ← Acoustic Physics Enriched (5,050 entries: 2,061 DSP measured)
│   ├── onomatopoeia_dictionary_kr.csv           ← Full Version (5,050 entries)
│   ├── onomatopoeia_dictionary_kr.json          ← Full Version JSON (5,050 entries)
│   ├── onomatopoeia_dictionary_kr_compact.csv   ← Data-Compressed Version CSV (5,050 entries)
│   ├── onomatopoeia_dictionary_kr_compact1.json ← Data-Compressed Version JSON 1 (Numeric bitmasks, 5,050 entries)
│   └── onomatopoeia_dictionary_kr_compact2.json ← Data-Compressed Version JSON 2 (Seed Compression / 語根圧縮, 2,985 seeds)
│
├── af/  (African Ideophones Dictionary - 9 Languages, 245 Seed Roots)
│   ├── onomatopoeia_dictionary_af.csv           ← Full Version CSV (245 seed entries)
│   ├── onomatopoeia_dictionary_af.json          ← Full Version JSON (245 seed entries)
│   ├── onomatopoeia_dictionary_af_compact.csv   ← Data-Compressed Version CSV (245 seed entries)
│   ├── onomatopoeia_dictionary_af_compact1.json ← Data-Compressed Version JSON 1 (Numeric bitmasks, 245 seed entries)
│   └── onomatopoeia_dictionary_af_compact2.json ← Seed-Compressed Version JSON 2 (245 seed entries)
│
└── troje_gait/                                  ← Biomechanical Gait Synthesis Benchmark (Troje, 2002)
    ├── TROJE_GAIT.md
    ├── extract_gait_data.py
    └── gait_data.json
```

---

## Dataset Variations

### 1. Master & Regional Enriched Version (`onomatopoeia_dictionary_enriched.json` / `jp_enriched.json` / `kr_enriched.json`)
- **Features**: Highest-precision multimodal dataset integrating **3D dancer motion capture (30fps upper-body 11 joints)** and **empirical acoustic physical signal extraction**.
- **Kinematic Grounding (`mocap_kinematics`)**:
  - `measured_kinematics_16d`: 3D Arm-to-Arm Torsion Volume, Elbow-Spine Enclosure Area, Flexion $\sin \theta$, Miniature Space (VS-Mode) ratio, Fingertip Jerk Spike, Virtual Stiffness $K_{\text{est}}$, and Laban Effort 4-Axes.
  - `residual_dynamics_delta`: Sound-symbolic modulation offsets ($\Delta \text{Weight}, \Delta \text{Time}, \Delta \text{Flow}, \Delta \text{Jerk}, \Delta \text{Stiffness}$).
  - `verb_context_realization`: Contextual 3D motion topologies stratified by Base Action / Verb (`STRIKE_HIT`, `TWIST_TORSION`, `REACH_EXTEND`, `GENERAL_MOTION`, etc.).
- **Empirical Acoustic Physics (`measured_acoustic` & `effort_delta`)**:
  - Direct audio DSP analysis: Attack time, decay slope (dB/s), $F_0$ contour (mean/min/max/slope), peak RMS, energy jerk, spectral centroid, and spectral flux.
  - Empirical Laban Effort (`measured_effort`) and theoretical divergence vectors (`effort_delta`, cosine similarity, euclidean distance).
- **Scale**: 7,438 entries total (JP: 2,143 expanded from 2,061 by +82 newly discovered performance words) with 167 Mocap groundings and 4,122 empirical audio DSP measurements.

### 2. Full Version (`onomatopoeia_dictionary_XX.csv` / `.json`)
- **Features**: Natural language dictionary containing English definitions (`meaning_en`), sound-symbolic rationales (`rationale`), Romanization / pronunciation, tone patterns, and semantic category names.

### 3. Data-Compressed Version 1 (`onomatopoeia_dictionary_XX_compact1.json` / `.csv`)
- **Features**: Strips natural language text to minimize payload size (65–80% reduction). Category metadata is represented as **numeric bitmasks** (`cat_bit`, `dom_bit`, `int_bit`, `morph_bit`, `stem_bit`) for millisecond-level filtering.

### 4. Seed-Compressed Version 2 (`onomatopoeia_dictionary_XX_compact2.json` / 語根圧縮)
- **Features**: Decomposes words into core sound-symbolic **Seeds (語根)** and **Delta Modifiers** (consonant shifts, vowel tone shifts, morphological templates).
- **Compression**: JP (2,061 words $\rightarrow$ 1,066 seeds, 1.26 MB), KR (5,050 words $\rightarrow$ 2,985 seeds, 3.28 MB), AF (245 seeds, 0.15 MB). Enables ultra-low-token injection for LLM prompts and procedural runtime generation.

---

## Vector Schema (16 Axes + Accent + Metadata)

### Category Metadata (Bitmasks & Categorical Codes)
- **Category (`category` / `cat_bit`)**: Phonomime (Voice: 1), Phenomime (Sound: 2), Psychomime (State/Manner: 4), Pathomime (Emotion: 8), Algomime (Pain: 16).
- **Domain (`domain` / `dom_bit`)**: Texture (1), Dynamics (2), Temperature (4), Speed/Tempo (8), Color/Light (16), Density/Distance (32), Relationship (64), Silence (128), Taste (256), Mass/Weight (512), Smell (1024), Emotion (2048), Weather/Nature (4096), Living Beings (8192), Human Body/Physiology (16384).
- **Polarity (`polarity` / `pol_code`)**: Positive (1), Negative (2), Neutral (0).
- **Intensity (`intensity` / `int_bit`)**: Unvoiced/Light (1), Voiced/Heavy (2), Semi-voiced/Crisp (4).
- **Tone (`tone` / `tone_code`)**: Bright/Light/Small (1), Dark/Heavy/Large (2), Neutral (0).
- **Morphology (`morphology` / `morph_bit`)**: Reduplication (1), Geminate (2), Moraic Nasal (4), -ri Ending (8), Long Vowel (16), Single/Other (32).
- **Stem Origin (`stem_origin` / `stem_bit`)**: Mimetic Pure Root (1), Verb-derived (2), Adjective-derived (4), Noun-derived (8), Adverbial/Functional (16), Somatic/Body-derived (32).

### Category A: Laban Effort (Instantaneous Movement Quality)
- `effort.weight` ($x_1$): Weight (0: Light ↔ 9: Heavy)
- `effort.time` ($x_2$): Attitude toward Time (0: Sustained ↔ 9: Sudden)
- `effort.space` ($x_3$): Space (0: Indirect ↔ 9: Direct)
- `effort.flow` ($x_4$): Flow (0: Free ↔ 9: Bound/Inhibited)

### Category B: Acoustic Physics
- `acoustic.hardness` ($x_5$): Hardness (0: Rigid ↔ 9: Fluid)
- `acoustic.moisture` ($x_6$): Moisture (0: Dry ↔ 9: Saturated)
- `acoustic.freq_hz` ($x_{7\text{hz}}$): Acoustic Center Frequency (100–3500 Hz / African Tone scaling)
- `acoustic.freq_norm` ($x_{7\text{norm}}$): $\log_{10}$ / linear Normalized Frequency (0–9)
- `acoustic.decay` ($x_8$): Sound Decay (0: Sustained ↔ 9: Sudden Cutoff)

### Category C: Extended Sensory & Fluid Dynamics
- `extended.reynolds` ($x_{9\text{re}}$): Oral Airflow Reynolds Number (100–20000)
- `extended.reynolds_norm` ($x_{9\text{norm}}$): Normalized Reynolds Number (0–9)
- `extended.boyle` ($x_{10}$): Boyle Pressure Number / Arousal Intensity (0–9)
- `extended.temp_code` ($x_{11}$): Categorical Temperature (`ccc` ↔ `hhh`)
- `extended.temp_ord` ($x_{11\text{ord}}$): Ordinal Temperature (0–8)
- `extended.color_hex` ($x_{12}$): sRGB Color HEX
- `extended.lab` ($L, a, b$): CIELAB Color Coordinates (D65)

### Category D: Phrasing & Meter (Phrase Scale)
- `phrasing.accent` ($x_{13}$): Peak Timestamp / Tone Pattern Code
- `phrasing.contour` ($x_{14}$): Envelope Trend / Frequency Contour Slope
- `phrasing.meter` ($x_{15}$): Onset Density / Metric Regularity
- `phrasing.regularity` ($x_{16}$): Rhythmic Surface Regularity (orthogonal to spatial turbulence $x_9$)

---

## Raw URL Access

### Master Multimodal Dataset (JP, KR, AF: 7,438 entries)
- **Master Enriched JSON (18.8 MB)**: `https://raw.githubusercontent.com/richiowaki3/OnomaDict/main/data/onomatopoeia_dictionary_enriched.json`

### Japanese (JP: 2,143 entries)
- **Enriched JSON (3D Mocap & DSP, 2,143 entries, 7.7 MB)**: `https://raw.githubusercontent.com/richiowaki3/OnomaDict/main/data/jp/onomatopoeia_dictionary_jp_enriched.json`
- **Full JSON (2,061 entries)**: `https://raw.githubusercontent.com/richiowaki3/OnomaDict/main/data/jp/onomatopoeia_dictionary_jp.json`
- **Compact JSON 1 (Numeric Bitmasks, 2,061 entries)**: `https://raw.githubusercontent.com/richiowaki3/OnomaDict/main/data/jp/onomatopoeia_dictionary_jp_compact1.json`
- **Compact JSON 2 (Seed Compression, 1,066 seeds, 1.26 MB)**: `https://raw.githubusercontent.com/richiowaki3/OnomaDict/main/data/jp/onomatopoeia_dictionary_jp_compact2.json`

### Korean (KR: 5,050 entries)
- **Enriched JSON (Acoustic DSP, 5,050 entries)**: `https://raw.githubusercontent.com/richiowaki3/OnomaDict/main/data/kr/onomatopoeia_dictionary_kr_enriched.json`
- **Full JSON (5,050 entries)**: `https://raw.githubusercontent.com/richiowaki3/OnomaDict/main/data/kr/onomatopoeia_dictionary_kr.json`
- **Compact JSON 1 (Numeric Bitmasks, 5,050 entries)**: `https://raw.githubusercontent.com/richiowaki3/OnomaDict/main/data/kr/onomatopoeia_dictionary_kr_compact1.json`
- **Compact JSON 2 (Seed Compression, 2,985 seeds, 3.28 MB)**: `https://raw.githubusercontent.com/richiowaki3/OnomaDict/main/data/kr/onomatopoeia_dictionary_kr_compact2.json`

### African Ideophones (AF: 9 Languages, 245 seed roots)
- **Full JSON (245 entries)**: `https://raw.githubusercontent.com/richiowaki3/OnomaDict/main/data/af/onomatopoeia_dictionary_af.json`
- **Compact JSON 1 (Numeric Bitmasks, 245 entries)**: `https://raw.githubusercontent.com/richiowaki3/OnomaDict/main/data/af/onomatopoeia_dictionary_af_compact1.json`
- **Compact JSON 2 (Seed Compression, 245 seeds, 0.15 MB)**: `https://raw.githubusercontent.com/richiowaki3/OnomaDict/main/data/af/onomatopoeia_dictionary_af_compact2.json`

## 🤖 Developer & AI Agent Integration Guide

If you are an AI assistant, autonomous agent, or developer integrating OnomaDict into animation, robotics, audio DSP, or game engines:

### 1. How to Query Core Physical & Cognitive Vectors (Backward-Compatible)
Existing applications can continue querying canonical 16-axis vectors directly without breaking changes:
```python
# Canonical 16-axis vector representation
v_weight = entry["effort"]["weight"]      # x1 (0-9)
v_time   = entry["effort"]["time"]        # x2 (0-9)
v_space  = entry["effort"]["space"]       # x3 (0-9)
v_flow   = entry["effort"]["flow"]        # x4 (0-9)
v_hard   = entry["acoustic"]["hardness"]  # x5 (0-9)
v_decay  = entry["acoustic"]["decay"]     # x8 (0-9)
```

### 2. How to Query 3D Kinematics & Motion Capture (Decoupled Layer)
For dance choreography, character animation, and robotics:
```python
kinematics = entry.get("mocap_kinematics")
if kinematics:
    # 1. Physical 16D body envelope
    m_16d = kinematics["measured_kinematics_16d"]
    torsion_vol    = m_16d["x5_torsion_volume"]   # 3D Arm-to-Arm Torsion Volume (m³)
    enclosure_area = m_16d["x6_enclosure_area"]   # Elbow-Spine Enclosure Area (m²)
    jerk_spike     = m_16d["x13_jerk_spike"]      # Fingertip Jerk Spike (m/s³)
    stiffness_k    = m_16d["x14_stiffness_k"]     # Virtual Joint Stiffness K_est
    
    # 2. Residual Dynamics (Sound-Symbolic modulation offset)
    delta = kinematics["residual_dynamics_delta"]
    d_weight = delta["delta_weight"]  # Bias to add to base action
    d_time   = delta["delta_time"]
    
    # 3. Action Context Topology (Stratified by base verb)
    verb_contexts = kinematics.get("verb_context_realization", {})
    strike_profile = verb_contexts.get("STRIKE_HIT") # e.g. when paired with hitting
```

### 3. How to Query Empirical Audio DSP Measurements
For procedural sound design, Foley, and audio analysis:
```python
dsp = entry.get("measured_acoustic")
if dsp:
    attack_ms   = dsp["attack_time_ms"]
    decay_slope = dsp["decay_slope_db_per_sec"]
    f0_mean     = dsp["f0_mean_hz"]
    energy_jerk = dsp["max_energy_jerk"]
    centroid_hz = dsp["mean_spectral_centroid_hz"]
```

### 4. Which Dataset File to Load?
- **Full Multimodal Grounded**: Load `data/onomatopoeia_dictionary_enriched.json` (7,438 entries, 18.8 MB).
- **Japanese High-Precision**: Load `data/jp/onomatopoeia_dictionary_jp_enriched.json` (2,143 entries, 7.7 MB).
- **Fast In-Memory / Filter**: Load `data/jp/onomatopoeia_dictionary_jp_compact1.json` (Bitmask, 1.47 MB).
- **LLM Prompt / Token Saver**: Load `data/jp/onomatopoeia_dictionary_jp_compact2.json` (1,066 seeds, 1.26 MB).

---

## Procedural Audio Synthesis Engine

A pure Python, lightweight procedural synthesis engine ([`src/onomato_synth.py`](src/onomato_synth.py)) is included to generate real-time onomatopoeia audio from dictionary entries without external WAV dependencies.

It cross-morphs **Human Vocal Tract Formants (F1, F2)** with **Physical Impact Resonators (Sub-Kick, Modal Decay, Noise)**:

```python
from src.onomato_synth import OnomatoSynthesizer

synth = OnomatoSynthesizer(sample_rate=44100)

# Generate audio arrays directly (float32 numpy array, -1.0 to 1.0)
audio_impact = synth.synthesize("ドカン", duration=0.6, vocalness=0.1) # Heavy physical shockwave
audio_crisp  = synth.synthesize("カツン", duration=0.3, vocalness=0.2) # Crisp modal click
audio_voice  = synth.synthesize("オギャー", duration=0.8, vocalness=0.8) # Vocal state

# Save to WAV
synth.save_wav("dokan.wav", audio_impact)
```

---

## Synchronization Pipeline

The repository provides [`sync_to_onomadict.py`](sync_to_onomadict.py) to synchronize calibrated multimodal dictionaries from upstream research frameworks (`Project-KineticChain` / `MotionAnalysis`) directly into OnomaDict with automated schema verification:

```bash
python sync_to_onomadict.py
```

---

## License
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) (Creative Commons Attribution 4.0 International).  
Free to use, modify, and redistribute with attribution to Richi Owaki and Unexplored Onomatopoeia Dictionary.
