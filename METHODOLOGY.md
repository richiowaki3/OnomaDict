# Methodology and Theoretical Background

Overview of the construction methodology, theoretical references, physical signal processing, biomechanical motion capture grounding, and decoupled machine learning pipeline of the **Unexplored Onomatopoeia Dictionary (JP, KR, AF)**.

---

## 1. Design Philosophy

This dictionary formalizes Japanese, Korean, and African onomatopoeia/ideophones as coordinates in a shared latent multidimensional space across acoustic physics, human biomechanics, and sensory perception. It externalizes the Transformer architecture (Encoder $\rightarrow$ Shared Latent Space $\rightarrow$ Decoder): sensory-physical perception serves as the shared intermediate representation, while each language's phonological and sound-symbolic rules act as language-specific encoders and decoders.

The project operates as an empirical conversion hub connecting dance choreography, acoustic synthesis, computer graphics, motion design, robotics, and natural language processing.

Originating from the unmapped blank regions in the tactile matrix of onomatopoeia (Hayakawa, Matsui & Watanabe, 2010), this research addresses the foundational question: *Do physical sensations and kinematic movement qualities exist for which no word yet exists in natural language?*

---

## 2. Multimodal Vector Structure (16 Axes + Empirical Layers)

| Category | Axes / Parameters | Theoretical Origin / Measurement Source |
| :--- | :--- | :--- |
| **A. Effort** | $x_1$ Weight, $x_2$ Time, $x_3$ Space, $x_4$ Flow | Laban Movement Analysis (LMA Effort Factors) |
| **B. Acoustic** | $x_5$ Hardness, $x_6$ Moisture, $x_7$ Frequency, $x_8$ Decay | Acoustic Physics & Signal Processing |
| **C. Extended** | $x_9$ Reynolds, $x_{10}$ Boyle, $x_{11}$ Temperature, $x_{12}$ Color ($\rightarrow$ CIELAB) | Fluid Dynamics, Haptics, and Colorimetry |
| **D. Phrasing** | $x_{13}$ Accent, $x_{14}$ Contour, $x_{15}$ Meter, $x_{16}$ Regularity | Phrase-scale Meter & Rhythmic Envelope |
| **Empirical DSP** | `measured_acoustic`, `measured_effort`, `effort_delta` | Audio Signal Processing (Attack, Decay, $F_0$, Jerk, Centroid) |
| **Kinematic Grounding** | `measured_kinematics_16d`, `residual_dynamics_delta` | 3D Mocap (30fps 11 joints: Torsion, Enclosure, Jerk, Stiffness) |

### Purification of $x_2$ Time vs. Acoustic Decay ($x_8$)
- **$x_2$ Time** is defined strictly as the internal **attitude toward time** (sudden vs. sustained impulse), representing pure kinematic effort quality. It does not measure physical sound duration.
- **$x_8$ Decay** captures the physical acoustic decay, reverberation, and ADSR envelope cutoff in Category B.

### Epistemological Layering (Naïve Physics vs. Real Physics vs. Biomechanics)
- **Category A (Effort)** represents human perceptual and embodied movement quality — **Naïve Physics** (an observer-dependent cognitive model of motion).
- **Categories B & C (Reynolds Fluid Dynamics, Acoustic Physics)** represent **Real Physics** (measurable fluid mechanics and acoustic signal parameters).
- **Empirical Grounding (`mocap_kinematics`, `measured_acoustic`)** provides measurable **Ground Truth physical and kinematic observations**, anchoring cognitive models to real-world physical phenomena.

---

## 3. Decoupled Hierarchical Kinematics Pipeline

In choreography and biomechanics, an onomatopoeia does not occur in an abstract spatial vacuum; it modulates an underlying **Base Action / Verb** (e.g., *STRIKE_HIT*, *TWIST_TORSION*, *REACH_EXTEND*).

To address this without corrupting the canonical 16-dimensional coordinate system, the **Decoupled Hierarchical Pipeline** stratifies motion into three operational layers:

```
[Input: Base Action (Verb)] + [Input: Onomatopoeia (Texture/Effort)]
              │                                      │
              ▼                                      ▼
   【Layer 1: Base Geometry】            【Layer 2: Residual Dynamics】
    - Arm Torsion Volume (x5)             - Jerk Spike Burst (x13)
    - Enclosure Cross-Section (x6)        - Virtual Stiffness K_est (x14)
    - Elbow Flexion sin (x7)              - Laban Modulation ΔEffort (x1-x4)
    - VS-Mode Miniature Ratio (x8)
              └──────────────────┬───────────────────┘
                                 ▼
                 【Layer 3: Decoupled Kinematic Fusion】
                 Real-time 3D Joint Trajectory & Synthesis
```

1. **Base Action Geometry**: Captures gross body envelope, spatial enclosure, and kinematic posture defined by the verb.
2. **Residual Sound-Symbolic Dynamics ($\Delta$)**: Captures high-frequency acceleration spikes, muscle stiffness modulation, and temporal timing offsets injected specifically by the onomatopoeia.
3. **Context Realization (`verb_context_realization`)**: Allows the same onomatopoeia (e.g., *dokan*) to realize distinct spatial topologies depending on whether it describes hitting, jumping, or expanding.

---

## 4. Empirical Acoustic Analysis Pipeline (Analysis-by-Synthesis)

To ground Category B and Category D parameters, WAV audio recordings and TTS renditions undergo automated DSP analysis:

1. **Transient & Envelope Detection**: Segmenting onset attack time ($\tau_{\text{attack}}$) and energy decay slope ($\text{dB/s}$).
2. **Frequency & Pitch Trajectory**: Autocorrelation and YIN algorithms track fundamental pitch ($F_0$ mean, min, max, and contour slope).
3. **Spectral Coloration**: Frame-to-frame Spectral Centroid and Spectral Flux quantify brightness and timbral dynamism.
4. **Energy Jerk**: The second time-derivative of RMS envelope measures acoustic impact shockwaves.
5. **Effort Delta Calibration (`effort_delta`)**: Compares measured audio dynamics against dictionary theoretical Effort, computing directional cosine similarity and Euclidean distance for model calibration.

---

## 5. Machine Learning & Phonetic Synthesis Pipeline

1. **Morphological Template Separation**: Words are decomposed into structural morphological classes (reduplications, geminates, moraic nasals, -ri endings) to decouple root symbolism from structural template effects.
2. **Phoneme Sub-dictionary & Feature Mapping**: Word roots are expanded into consonant, vowel, voicing, palatalization, and terminal features. Ridge regression models learn forward mappings from phonological features to 16D vectors.
3. **Inverse Coordinate Generation**: Candidate phoneme sequences are systematically sampled $\rightarrow$ coordinates farthest from existing lexical items are identified via $k$-NN distance $\rightarrow$ articulatory constraints filter candidates $\rightarrow$ discovering unmapped sensory lexical gaps.
4. **Procedural DSP Synthesis (`src/onomato_synth.py`)**: Translates vector coordinates into dual-engine physical audio (vocal tract formants F1/F2 crossed with modal impact resonators, sub-kick shockwaves, and decay damping).

---

## 6. Key Scientific Findings

- **Physical Law Constraint ($x_2 \times x_8$)**: The correlation between $x_2$ Time (impulse) and $x_8$ Decay ($r \approx 0.82$) reflects the natural physical law that sudden impact collisions decay rapidly.
- **Orthogonality of Temporal Jitter ($x_{16}$) and Spatial Turbulence ($x_9$)**: Rhythmic timing jitter ($x_{16}$) and airflow turbulence ($x_9$) exhibit near orthogonality ($r \approx -0.03$), validating the structural independence of temporal versus spatial micro-irregularities.
- **Decoupled Kinematic Independence**: In 3D motion capture analysis, fingertip Jerk spikes ($x_{13}$) and spatial torsion volume ($x_5$) are structurally decoupled, demonstrating that expressive qualitative nuance can modulate arbitrary spatial trajectories.
- **Direct Sound Symbolism Limits on Temperature**: Direct phonetic symbolism for thermal states is constrained primarily to aspirated breath flow (e.g., *ho-*). Most thermal terms convey temperature indirectly via motion rate, viscosity, or acoustic resonance.

---

## 7. Theoretical References

- **Noguchi, M.** — *Human Being as a Primordial Life Form*: Embodied language and movement exploration.
- **Laban, R.** — *Movement Analysis*: Effort Theory (Weight, Time, Space, Flow).
- **Hayakawa, T., Matsui, S., & Watanabe, J. (2010)** — "Tactile Map of Onomatopoeia," *Transactions of the Virtual Reality Society of Japan*, 15(3), 487–490.
- **TECHTILE (YCAM & Keio University, 2011–2012)** — Haptic-audio cross-modal transformation toolkit.
- **Troje, N. F. (2002)** — "Decomposing biological motion: A framework for analysis and synthesis of walking sounds and gait," *Journal of Vision*, 2(5), 371–387.
- **Hamano, S. (1998)** — *The Sound-Symbolic System of Japanese*, CSLI Publications.
- **Dingemanse, M. (2012)** — Implicational hierarchy of ideophones.
- **Choreographic Lineage**: CCL (Choreographic Coding Lab; The Forsythe Company / Motion Bank), RAM (Reactor for Awareness in Motion, YCAM).

---

## 8. Authorship & Project Evolution

- **v1.0 (2025)**: Initial Prototype (Richi Owaki + Gemini) — 708 Japanese onomatopoeia mapped across initial physical axes.
- **v2.0 (2026.06)**: Category D Expansion — 16-dimensional vector formalization, UniDic pitch accent, Troje gait biomechanics benchmark.
- **v3.0 (2026.09.11)**: Multilingual Expansion & Seed Compression — Japanese (2,061 words) and Korean (5,050 words) with dual-tier data compression (`compact1` numeric bitmasks, `compact2` seed-delta compression) and 9 African ideophone languages (245 seed roots).
- **v3.1 (2026.09.23)**: Procedural Audio DSP Engine — Added `src/onomato_synth.py` and empirical acoustic physics dictionaries (`onomatopoeia_dictionary_jp/kr_enriched.json`) with direct audio signal metrics and `effort_delta`.
- **v4.0 (2026.11)**: Multimodal 3D Mocap Kinematic Grounding — Integrated 30fps 11-joint dancer motion capture (167 entries), expanded Japanese dictionary to 2,143 words (+82 newly discovered performance words), unified 7,438-entry Master Dictionary, and introduced the Decoupled Hierarchical Kinematics architecture.
