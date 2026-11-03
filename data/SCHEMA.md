# Technical Specification: Onomatopoeia Vector & Multimodal Schema

This document provides a comprehensive technical specification of the vector structure, metadata, bitmask classification schema, **empirical acoustic DSP parameters**, and **3D Mocap kinematic grounding** used in the Unexplored Onomatopoeia Dictionary (`onomatopoeia_dictionary_enriched.json`, `data/jp/`, `data/kr/`, `data/af/`).

---

## 1. Epistemological Foundation (Naïve Physics vs. Real Physics)

The physical axes in this dictionary are categorized across three epistemological domains:

1. **Naïve Physics (Subjective Perception / Cognitive Model)**: The internal quality of movement and tactile sensation as perceived and performed by humans (observer-dependent model). $\rightarrow$ **Category A (Laban Effort)**.
2. **Real Physics (Objective Physical Measurements)**: Fluid dynamics and acoustic wave equations. $\rightarrow$ **Category B (Acoustic Physics)** and **Category C (Reynolds Fluid Dynamics)**.
3. **Kinematic Grounding (Biomechanical Realization)**: Empirical 3D body motion capture (30fps upper-body 11 joints) and audio DSP signal extraction. $\rightarrow$ **`mocap_kinematics`** and **`measured_acoustic`**.

> **Caution**: Distance metrics and machine learning models must not treat Category A (cognitive Effort) and Categories B/C/Kinematic (measurable physical quantities) as equivalent isotropic dimensions without proper domain weighting.

---

## 2. Bitmask & Classification Schema

By employing bitwise operations (powers of 2), multiple attributes are combined into single compact integers, enabling millisecond-level filtering and multi-label search with minimal memory footprint.

### 2.1 `cat_bit` — Classical 5-Category Bitmask
Categorizes the fundamental expressive function of the word based on sound symbolism.

| Bit Value | Binary | Category Name | Description & Examples |
| :--- | :--- | :--- | :--- |
| **`1`** | $2^0$ | **Voice (擬声語 / Phonomime)** | Human or animal vocal sounds (*ahaha*, *bow-wow*, *하하하*) |
| **`2`** | $2^1$ | **Sound Effect (擬音語 / Phenomime)** | Inanimate physical or environmental sounds (*bang*, *drip*, *쿵*) |
| **`4`** | $2^2$ | **State & Motion (擬態語 / Psychomime)** | Visual motion, physical states (*sparkling*, *반짝반짝*) |
| **`8`** | $2^3$ | **Emotion (擬情語 / Pathomime)** | Psychological feelings, moods (*fluttering*, *두근두근*) |
| **`16`** | $2^4$ | **Somatosensory Pain (擬痛語 / Algomime)** | Bodily pain or physical discomfort (*throbbing*, *찌릿찌릿*) |

### 2.2 `dom_bit` — Sensory & Semantic Domain Bitmask
Defines multi-sensory domains and contextual applications.

| Bit Value | Binary | Domain Name | Description & Coverage |
| :--- | :--- | :--- | :--- |
| **`1`** | $2^0$ | **Texture & Touch** | Surface feel, hardness, elasticity (smooth, sticky, rough) |
| **`2`** | $2^1$ | **Dynamics & Motion** | Physical movement, trajectory, oscillation, impact |
| **`4`** | $2^2$ | **Temperature** | Thermal sensations (piping hot, freezing cold) |
| **`8`** | $2^3$ | **Speed & Rhythm** | Tempo, timing, acceleration, burst frequency |
| **`16`** | $2^4$ | **Color & Light** | Brightness, luminescence, optical patterns |
| **`32`** | $2^5$ | **Density & Distance** | Spatial concentration, distance, alignment |
| **`64`** | $2^6$ | **Connection & Relation** | Interpersonal intimacy, friction, binding |
| **`128`** | $2^7$ | **Silence & Quietness** | Muffled sounds, quiet environments, tranquility |
| **`256`** | $2^8$ | **Taste & Flavor** | Food textures, gustatory sensations (crispy, juicy) |
| **`512`** | $2^9$ | **Mass & Weight** | Heaviness, lightness, gravitational impact |
| **`1024`** | $2^{10}$| **Smell & Odor** | Olfactory qualities and scents |
| **`2048`** | $2^{11}$| **Psychological / Emotion** | Mental states, stress, excitement, relaxation |
| **`4096`** | $2^{12}$| **Weather & Nature** | Rain, wind, thunder, atmospheric phenomena |
| **`8192`** | $2^{13}$| **Creatures & Animals** | Animal cries, insect movements, barks, meows |
| **`16384`**| $2^{14}$| **Physiology & Body** | Internal organ sensations, pulse, heartbeat |

### 2.3 `pol_code` — Affective Polarity Code
Affective valence and comfort level:
- **`1`**: **Positive / Pleasant (快)** — Comfortable, enjoyable, gentle.
- **`2`**: **Negative / Unpleasant (不快)** — Painful, irritating, distressed.
- **`0`**: **Neutral (中立)** — Objective physical description.

### 2.4 `int_bit` — Phonetic Intensity & Consonant Class
- **Japanese System**: `1`: Voiceless (清音), `2`: Voiced (濁音), `4`: Semi-Voiced (半濁音).
- **Korean Triad System**: `1`: Plain (평음), `2`: Aspirated (거센소리), `4`: Tense (된소리).

### 2.5 `tone_code` — Vowel Resonance & Tone Code
- **`1`**: **Bright Tone (陽母音)** — Light, high pitch, small scale (/a/, /i/, /e/ in JP; ㅏ, ㅗ in KR).
- **`2`**: **Dark Tone (陰母音)** — Heavy, low pitch, large scale (/u/, /o/ in JP; ㅓ, ㅜ, ㅡ in KR).
- **`0`**: **Neutral Tone**.

### 2.6 `morph_bit` — Morphological Pattern Bitmask
`1`: Reduplication (畳語), `2`: Geminate/Coda (促音/받침), `4`: Moraic Nasal (撥音), `8`: State-Change "-ri" / Single, `16`: Long Vowel (長音), `32`: Suffix/Derivative.

### 2.7 `stem_bit` — Etymological Derivation Origin Bitmask
`1`: Pure Mimetic Root, `2`: Verb-Derived, `4`: Noun-Derived, `8`: Adjective-Derived, `16`: Adverbial/Functional, `32`: Somatic/Body-Derived.

---

## 3. Core 16 Vector Axes ($x_1 - x_{16}$)

Vector representation: $V = [A / B / C / D]$

### Category A: Laban Effort (Instantaneous Movement Quality)
- **`x1` Weight** (0: Light $\leftrightarrow$ 9: Heavy): Kinetic effort quality, internal mass.
- **`x2` Time** (0: Sustained $\leftrightarrow$ 9: Sudden): Attitude toward time (impulse vs. sustained), distinct from sound duration.
- **`x3` Space** (0: Indirect $\leftrightarrow$ 9: Direct): Trajectory focus and straightness.
- **`x4` Flow** (0: Free $\leftrightarrow$ 9: Bound): Impedance, joint stiffness, resistance to stopping.

### Category B: Acoustic Physics (Acoustic Mechanics)
- **`x5` Hardness** (0: Rigid $\leftrightarrow$ 9: Fluid): Structural stiffness of colliding source.
- **`x6` Moisture** (0: Dry $\leftrightarrow$ 9: Saturated): Acoustic humidity / damping.
- **`x7_hz` Frequency**: Estimated center frequency in Hz.
- **`x7_norm` Frequency (Normalized)** (0 $\leftrightarrow$ 9): Log-normalized frequency.
- **`x8` Decay** (0: Sustained $\leftrightarrow$ 9: Sudden Cutoff): Acoustic tail / decay rate.

### Category C: Extended Sensory & Fluid Dynamics
- **`x9_re` Reynolds Number**: Oral airflow Reynolds number ($100 - 20000$).
- **`x9_norm` Reynolds (Normalized)** (0 $\leftrightarrow$ 9): Log-normalized Reynolds number.
- **`x10` Boyle Number** (0 $\leftrightarrow$ 9): Pressure change, compressibility, cavitation.
- **`x11` Temperature**: Categorical thermal rating (`ccc` to `hhh`).
- **`x11_ord` Temperature (Ordinal)** (0 $\leftrightarrow$ 8): Numeric scale.
- **`x12` Color**: sRGB HEX string.
- **`L`, `a`, `b` CIELAB**: Standard D65 color coordinates.

### Category D: Phrasing & Meter (Phrase Scale)
- **`x13` Accent** (0: Impulse-leading $\leftrightarrow$ 9: Impact-lagging): Peak energy timestamp.
- **`x14` Contour** (0: Accelerating $\leftrightarrow$ 9: Decelerating): Energy envelope trend.
- **`x15` Meter** (0: Single-shot $\leftrightarrow$ 9: High Density Repetition): Onset density.
- **`x16` Regularity** (0: Regular $\leftrightarrow$ 9: Irregular / Jitter): Timing jitter (orthogonal to spatial turbulence $x_9$).

---

## 4. Empirical Acoustic Signal Features (`measured_acoustic` & `effort_delta`)

Present in enriched dictionary files (`data/onomatopoeia_dictionary_enriched.json`, `data/jp/onomatopoeia_dictionary_jp_enriched.json`, `data/kr/`).

### 4.1 `measured_acoustic` (Direct Audio Signal DSP)
- `duration_sec` (float): Total audio duration in seconds.
- `attack_time_ms` (float): Rise time from onset to peak amplitude (ms).
- `decay_slope_db_per_sec` (float): Rate of energy decay in dB/second.
- `f0_mean_hz`, `f0_min_hz`, `f0_max_hz` (float): Fundamental frequency tracking via autocorrelation/YIN.
- `f0_slope_hz_per_sec` (float): Pitch contour trajectory over the phrase.
- `peak_rms` (float): Maximum root-mean-square amplitude.
- `max_energy_jerk` (float): Second derivative of RMS energy envelope (sudden impulse impact).
- `mean_spectral_centroid_hz` (float): Timbral brightness centroid.
- `mean_spectral_flux` (float): Frame-to-frame spectral envelope rate of change.

### 4.2 `measured_effort` & `effort_delta` (Acoustic Calibration)
- `measured_effort`: Inferred Laban Effort 4-axes (`weight`, `time`, `space`, `flow`) computed directly from physical signal metrics.
- `effort_delta`: Divergence vectors between cognitive dictionary entries and physical acoustic execution:
  - `delta_weight`, `delta_time`, `delta_space`, `delta_flow`: Offset distances ($\text{Measured} - \text{Theoretical}$).
  - `cosine_similarity`: Directional alignment ($0.0 \sim 1.0$).
  - `euclidean_distance`: Total displacement in 4D Effort space.

---

## 5. 3D Mocap Kinematic Grounding (`mocap_kinematics`)

Derived from 30fps upper-body 11-joint motion capture of professional dancers. Grounded across 167 performance-verified onomatopoeia entries.

### 5.1 `measured_kinematics_16d` (Empirical Biomechanical Mapping)
Projects physical body geometry into a normalized 16-dimensional coordinate frame:

| Axis Field | Definition & Biomechanical Source | Unit / Range |
| :--- | :--- | :--- |
| **`x1_weight`** | Laban Weight: Downward acceleration and mass mobilization | $0.0 - 9.0$ |
| **`x2_time`** | Laban Time: Instantaneous jerk vs. sustained trajectory | $0.0 - 9.0$ |
| **`x3_space`** | Laban Space: Directness ratio of hand endpoint path | $0.0 - 9.0$ |
| **`x4_flow`** | Laban Flow: Boundness / joint resistance | $0.0 - 9.0$ |
| **`x5_torsion_volume`** | Arm-to-Arm 3D Torsion Volume: Convex hull envelope of left/right arm vectors | $\text{m}^3$ |
| **`x6_enclosure_area`** | Elbow-Spine Enclosure Cross-Section: Body enclosure projection | $\text{m}^2$ |
| **`x7_flexion_sin`** | Elbow Joint Flexion Angle sine: $\sin(\theta_{\text{elbow}})$ | $0.0 - 1.0$ |
| **`x8_vs_mode_ratio`** | Miniature Space (VS-Mode) Ratio: Proximal space confinement | $0.0 - 1.0$ |
| **`x13_jerk_spike`** | Fingertip Jerk Spike: Maximum $\frac{d^3 x}{dt^3}$ | $\text{m/s}^3$ |
| **`x14_stiffness_k`** | Virtual Joint/Muscle Stiffness: $K_{\text{est}} = \frac{|\text{Force}|}{|\Delta x|}$ | $\text{N/m}$ (scaled) |

### 5.2 `residual_dynamics_delta` (Sound-Symbolic Offsets)
Decouples onomatopoeia sound-symbolic modulation from base body movement. Represents the modulation bias injected by the onomatopoeia word:
- `delta_weight`, `delta_time`, `delta_space`, `delta_flow`: Normalized modulation offsets ($-1.0 \sim +1.0$).
- `delta_jerk`: Jerk burst modulation factor.
- `delta_stiffness`: Muscle tension/stiffness modulation factor.

### 5.3 `verb_context_realization` (Decoupled Hierarchical Stratification)
Contextual 3D motion topologies partitioned by base action verbs (`STRIKE_HIT`, `TWIST_TORSION`, `REACH_EXTEND`, `GENERAL_MOTION`):
- `base_geometry`: Base body posture envelope (`torsion_volume`, `enclosure_area`, `flexion_sin`, `vs_mode_ratio`).
- `residual_dynamics`: Fine-grained effort and jerk dynamics expressed during the specific action context.

---

## 6. License
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Free to use, modify, and distribute with attribution to Richi Owaki and Unexplored Onomatopoeia Dictionary.
