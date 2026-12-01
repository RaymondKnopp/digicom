---
marp: true
theme: default
paginate: true
math: katex
footer: 'DigiCom — EURECOM'
style: |
  section { font-size: 24px; padding: 40px 56px 50px 56px; align-content: start !important; }
  section h1 { font-size: 44px; }
  section h2 { font-size: 32px; margin: 0 0 0.35em 0; }
  section h3 { font-size: 26px; }
  section p, section li { margin: 0.12em 0; }
  section ul ul, section ol ul { font-size: 0.95em; }
  section table { font-size: 20px; margin: 0.3em 0; }
  section .katex-display { margin: 0.35em 0; }
  section img { display: block; margin: 0.4em auto 0 auto; }
  section.lead { align-content: center !important; }
---

<!-- _class: lead -->

# Digital Communications (DigiCom)

### Part 3 — Uplink random access: the 5G NR PRACH

Raymond Knopp, EURECOM

Lab session 3: `lab/lab3_prach.ipynb`

---

## Why random access?

- After the cell search (Labs 1–2: PSS, SSS, PBCH), the UE is synchronised to the **downlink** and knows the cell configuration (SIB1). It still cannot transmit data:
  - the gNB does not know the UE exists;
  - the UE does not know its distance to the gNB: its uplink would arrive **late by the round-trip time** $2d/c$ (33 µs at 5 km, more than the 2.3 µs cyclic prefix at 30 kHz).
- **Random access** solves both: the UE sends a **preamble** on the *Physical Random Access Channel* (PRACH). The gNB detects it, measures its delay and answers with a **timing advance**.
- Also used for: handover to a new cell, recovering lost uplink synchronisation, beam-failure recovery, scheduling requests when no PUCCH is configured.
- **Contention-based** (the UE picks a preamble at random: collisions possible) or **contention-free** (the gNB assigns the preamble, e.g. at handover).

---

## The 4-step random-access procedure — figure

![h:540](../figures/ra_procedure.svg)

---

## What the physical layer must provide

The PRACH preamble (Msg1) is the hardest uplink signal to receive:

- **$M$-ary signalling**: 64 preambles per occasion, i.e. a 6-bit message (the preamble index), chosen by the UE.
- **Multiple access**: several UEs can transmit in the same occasion; the gNB must detect all of them.
- **Delay estimation**: the gNB must measure each UE's round-trip delay to compute its timing advance.
- **No channel knowledge** at the gNB: detection must be **non-coherent**.
- **Very low SNR**: cell-edge UEs, before any power control; detection is required down to about −15 dB SNR in the PRACH band.
- **Low peak-to-average power ratio**, so that the UE can transmit at its maximum average power.

The answer: a long OFDM symbol built from a **Zadoff–Chu** sequence, with a cyclic prefix and a guard time that absorb the unknown delay.

---

## PRACH formats (TS 38.211 Table 6.3.3.1-1/-2)

| | $L_{RA}$ | $\Delta f_{RA}$ | sequence | cyclic prefix | typical use |
|---|---|---|---|---|---|
| format 0 | 839 | 1.25 kHz | 1 × 800 µs | 103 µs | cells up to ≈ 14.5 km (LTE-like) |
| format 1 | 839 | 1.25 kHz | 2 × 800 µs | 684 µs | very large cells (≈ 100 km) |
| format 2 | 839 | 1.25 kHz | 4 × 800 µs | 153 µs | coverage (repetitions), ≈ 22 km |
| format 3 | 839 | 5 kHz | 4 × 200 µs | 103 µs | high speed |
| A1…C2 | 139 | $15 \cdot 2^{\mu}$ kHz | 2–12 short symbols | short | small cells, FR2 (beam sweeping) |

- **Long sequences** (839) use a subcarrier spacing much smaller than the data (1.25 kHz vs 15/30 kHz). The symbol is long, which makes room for a long cyclic prefix and a high energy per preamble.
- **Short sequences** (139) use the **same** numerology as the data and repeat a short symbol: the gNB can change beam between repetitions.
- In this course: **format 0**, at the 61.44 Ms/s sampling rate of a 40–60 MHz cell.

---

## Format 0 at 61.44 Ms/s

Durations are given in units of $T_c = 1/(480\,\text{kHz} \cdot 4096) \approx 0.509$ ns, with $\kappa = 64$:

$$N_u = 24576\,\kappa\,T_c = 800\ \mu\text{s}, \qquad N_{CP}^{RA} = 3168\,\kappa\,T_c = 103.1\ \mu\text{s}$$

- At 61.44 Ms/s one sample is $32\,T_c$: **49152** samples of sequence and **6336** samples of cyclic prefix.
- A DFT of 49152 points at 61.44 Ms/s has bins of **1.25 kHz** $= \Delta f_{RA}$: the preamble is a single OFDM symbol with an IDFT of $2^{14} \cdot 3$ points (one radix-3 stage).
- Total: 903.1 µs; the remaining **96.9 µs** of the 1 ms subframe are a **guard time**.
- The UE transmits aligned to the downlink timing *it observes*, so the gNB receives the preamble **late by $2d/c$**.
  - The cyclic prefix keeps the gNB's DFT window inside the preamble.
  - The guard time keeps the preamble out of the next subframe.
  - Hence $2d/c < 96.9$ µs: $d < 14.5$ km.

---

## Format 0 timing — figure

![w:1160](../figures/prach_format0.svg)

---

## Zadoff–Chu sequences

The preamble starts from a **Zadoff–Chu** (ZC) sequence of prime length $L_{RA} = 839$:

$$x_u(i) = e^{-j\frac{\pi u\, i(i+1)}{L_{RA}}}, \qquad i = 0, \ldots, L_{RA}-1, \quad u = 1, \ldots, L_{RA}-1$$

- **Constant amplitude**: $|x_u(i)| = 1$, hence a low PAPR.
- **Ideal periodic autocorrelation**: $\sum_i x_u(i)\, x_u^*\big((i + \tau) \bmod L_{RA}\big) = 0$ for every $\tau \neq 0$, so all cyclic shifts of a root are **orthogonal**.
- **Constant cross-correlation**: two different roots have a periodic cross-correlation of magnitude $\sqrt{L_{RA}}$ at **every** lag (true for all pairs because $L_{RA}$ is prime): $-29$ dB with respect to the peak. Roots are **quasi-orthogonal**.
- Its **DFT is also a ZC sequence** (constant amplitude, times a phase), so the spectrum is flat.
- $x_{L_{RA}-u} = x_u^*$: roots come in conjugate pairs (129 and 710, 140 and 699, …). The cell broadcasts a *logical* root index (`prach-RootSequenceIndex`), mapped to physical roots $u$ by Table 6.3.3.1-3.

---

## Zadoff–Chu sequences — figure

![w:1160](../figures/zc_correlation.svg)

The same properties make the PSS (Lab 1) a good synchronisation signal; the LTE PSS is a ZC sequence of length 63.

---

## Cyclic shifts: 64 preambles from a few roots

$$x_{u,v}(n) = x_u\big((n + C_v) \bmod L_{RA}\big), \qquad C_v = v\,N_{CS}, \quad v = 0, \ldots, \lfloor L_{RA}/N_{CS} \rfloor - 1$$

- $N_{CS}$ comes from `zeroCorrelationZoneConfig` (SIB1, Table 6.3.3.1-5):

  | config | 1 | 3 | 5 | 7 | 9 | 10 | 12 | 13 | 15 |
  |---|---|---|---|---|---|---|---|---|---|
  | $N_{CS}$ | 13 | 18 | 26 | 38 | 59 | 76 | 119 | 167 | 419 |
  | shifts / root | 64 | 46 | 32 | 22 | 14 | 11 | 7 | 5 | 2 |

- Preambles are numbered by **increasing cyclic shift** of the first root, then the next logical root, until 64. Example: $N_{CS} = 26$: preambles 0–31 = root 129, $v$ = 0…31; preambles 32–63 = root 710.
- Two modulations at once: within a root, the message is the **position** (cyclic delay) of a known pulse, i.e. pulse-position modulation (orthogonal). Across roots, it is **quasi-orthogonal codes**.
- Extremes: 1 root × 64 shifts (tiny cell); 64 roots × no shift (huge cell).

---

## Cyclic shift and cell radius

- One ZC sample lasts $T_{ZC} = \frac{800\ \mu\text{s}}{839} = \frac{1}{L_{RA}\,\Delta f_{RA}} = 0.9535$ µs (58.6 samples at 61.44 Ms/s).
- A UE with shift $v$ and round-trip delay $D$ looks like shift $v$ moved by $D$. Preambles of the same root remain **orthogonal and distinguishable** as long as
$$D + \text{delay spread} < N_{CS}\,T_{ZC}$$
- Maximum cell radius $\approx c\,N_{CS}\,T_{ZC} / 2$: 3.7 km for $N_{CS} = 26$, 10.9 km for $N_{CS} = 76$.
- **Trade-off**: a larger cell needs longer shifts, hence fewer shifts per root and more roots per cell.
- **Root planning**: neighbouring cells must use different roots, or their UEs would trigger detections in each other. With 838 roots, a cell with 2 roots allows ~419 distinct cells, a cell with 13 roots only ~64.

---

## The transmitter — figure

![w:1160](../figures/prach_tx.svg)

---

## The transmitted signal

$$s(n) = \sum_{k=0}^{L_{RA}-1} y_{u,v}(k)\; e^{\,j 2\pi (k + k_{\text{first}})\, n / N_u},
\qquad n = -N_{CP}^{RA}, \ldots, N_u - 1, \qquad
y_{u,v} = \mathrm{DFT}_{L_{RA}}(x_{u,v})$$

- It is an OFDM symbol with 839 active subcarriers, written with the cyclic prefix as negative time indices. With an IDFT: map $y_{u,v}$ onto bins $k_{\text{first}}, \ldots, k_{\text{first}} + 838$ of a 49152-point grid, IDFT, then prepend the last 6336 samples.
- **Frequency position**: the occasion starts at `msg1-FrequencyStart` RBs from the start of the uplink BWP, and the sequence is offset by $\bar{k}$ inside its RBs (Table 6.3.3.2-1). Up to 8 occasions can sit side by side in frequency (`msg1-FDM`). In the lab we centre it: $k_{\text{first}} = -419$.
- **Bandwidth**: $839 \times 1.25$ kHz $= 1.049$ MHz, i.e. $N_{RB}^{RA} = 3$ RBs at 30 kHz (6 at 15 kHz), with the 25 remaining 1.25 kHz subcarriers left empty as guard.
- The PRACH is **not orthogonal** to the PUSCH (different subcarrier spacing and symbol timing): its $\mathrm{sinc}$ side lobes decay slowly, hence the guard subcarriers.

---

## Spectrum — figure

![w:1160](../figures/prach_spectrum.svg)

Format 0 preamble (CP included), centred on the carrier, over the 30 kHz resource-block grid of the uplink.

---

## Peak-to-average power ratio

- The preamble is **DFT-precoded OFDM** (SC-FDMA): a constant-amplitude sequence, moved to the frequency domain by a DFT and back by a larger IDFT. The result **interpolates** the 839 unit-amplitude samples.
- OFDM with independent symbols on 839 subcarriers is a sum of many independent terms: nearly Gaussian, with high peaks.

- PAPR ≈ 4.5 dB for the ZC preamble vs ≈ 9–10 dB for OFDM: ~5 dB more average power for the same amplifier.
- Why it matters: the UE's power amplifier must stay linear up to the peaks. Every dB of PAPR is a dB of **back-off** from its maximum output power, i.e. a dB of coverage lost at the cell edge, exactly where the PRACH must work.

---

## Peak-to-average power ratio — figure

![h:480](../figures/papr_ccdf.svg)

Probability that the instantaneous power exceeds the mean by more than $x$ dB (12 preambles vs 12 OFDM symbols of 49152 samples).

---

## The receiver — figure

![h:560](../figures/prach_rx.svg)

---

## The receiver: correlation in the frequency domain

1. Remove the CP, take the 49152-point DFT $R(k)$ **once** and extract the 839 PRACH subcarriers.
2. For each root $u$ of the cell: $Z_u(k) = R(k_{\text{first}} + k)\, Y_u^*(k)$, with $Y_u = \mathrm{DFT}_{839}(x_u)$. A product in frequency is a **circular correlation** in time.
3. $c_u(\tau) = \mathrm{IDFT}(Z_u)$ and the **power delay profile** $|c_u(\tau)|^2$.

- A preamble $(u, v)$ received with round-trip delay $D$ (in ZC samples) peaks at $\tau = (D - C_v) \bmod L_{RA}$. So the window of shift $v$ starts at lag $(L_{RA} - v N_{CS}) \bmod L_{RA}$: the windows appear in **decreasing** order of $v$, and the position inside the window is the delay.
- 839 is prime, so it has no fast transform: zero-pad $Z_u$ to **1024** points and use a radix-2 IFFT. One output bin is then $839/1024$ of a ZC sample, i.e. exactly **48 samples** at 61.44 Ms/s (0.78 µs).
- Several antennas (or repetitions): sum $|c_u(\tau)|^2$ over them (non-coherent combining).

---

## What limits detection

At the output of the correlator for root $u$, each lag contains:

- **Thermal noise**. In-band filtering gains $10\log_{10}(49152/839) = 17.7$ dB over the wideband SNR, and the correlation over 839 samples gains another $10\log_{10} 839 = 29.2$ dB. With noise only, $c_u(\tau)$ is complex Gaussian, so $|c_u(\tau)|^2/\sigma_c^2$ is **exponential** with mean 1.
- **UEs on other roots**: spread evenly over all lags at $-29$ dB below their own peak. With several strong UEs, this floor can dominate the noise: the receiver becomes **interference-limited**.
- **UEs on the same root**: exactly orthogonal, as long as each stays in its window.
- The **multipath** taps and the side lobes of the 1024-point interpolation spread each peak over a few bins around its position.

The gNB estimates $\sigma_c^2$ from the profile itself, e.g. with the **median** (a few peaks barely move it): for an exponential distribution, median $= \sigma_c^2 \ln 2$.

---

## Threshold and detection performance

- **False alarm**: noise exceeds $\gamma\,\sigma_c^2$ at one lag with probability $e^{-\gamma}$. Over the 1024 lags of a root, $P_{fa} \approx 1024\, e^{-\gamma}$. For $P_{fa} = 10^{-3}$ (the 3GPP test value): $\gamma = \ln(1024/10^{-3}) = 13.8$, i.e. **11.4 dB**.
- **Missed detection**: the peak $|h|^2 \bar\gamma$ (with $\bar\gamma \approx 839\cdot\mathrm{SNR}$) falls below $\gamma$. In Rayleigh fading, $P_{miss} = 1 - e^{-\gamma/\bar\gamma} \approx \gamma/\bar\gamma$: it only improves by 10× for every 10 dB.
- **$N_{rx}$ antennas**: sum the $|c|^2$ of the antennas. The noise-only sum is Gamma($N_{rx}$), so the threshold relative to $N_{rx}\sigma_c^2$ drops (11.4 → 9.2 → 7.3 dB for 1, 2, 4). AWGN: ~2.5 dB per doubling (3 dB minus the non-coherent combining loss); Rayleigh: diversity, slope $\mathrm{SNR}^{-N_{rx}}$.

---

## Threshold and detection performance — figure

![w:1160](../figures/detection_performance.svg)

Left: false alarm vs threshold. Right: missed detection at $P_{fa} = 10^{-3}$ per root, mean peak $= 839 \times$ SNR per antenna.

---

## Timing advance

- The delay estimate becomes the **timing-advance command** $T_A \in \{0, \ldots, 3846\}$ (12 bits) sent in the RAR (TS 38.213 §4.2):
$$N_{TA} = T_A \cdot 16 \cdot 64 / 2^{\mu} \quad (\text{in } T_c)$$
- For $\mu = 1$ (30 kHz), one step is $512\,T_c = 0.26$ µs = **16 samples** at 61.44 Ms/s (39 m of distance). The maximum, 3846 steps, is 1 ms: 150 km.
- The 1024-point correlator resolves 48 samples (3 TA steps); interpolating around the peak gives better. The goal is accuracy well within the 2.3 µs cyclic prefix of the 30 kHz uplink symbols.
- Afterwards, the gNB keeps the UE aligned with **MAC CE** timing-advance commands (relative, 6 bits) measured on PUSCH, SRS, or DMRS.

---

## Timing advance — figure

![h:540](../figures/timing_advance.svg)

---

## Pitfalls

- **UE beyond the cyclic-shift window** ($D > N_{CS} T_{ZC}$): the peak enters the window of shift $v - 1$. The gNB detects the **wrong preamble** with a small, wrong delay. The UE does not find its preamble ID (RAPID) in the RAR and retries; or two UEs end up colliding at Msg3. $N_{CS}$ must cover the cell radius.
- **Frequency offset / high speed**: a frequency offset multiplies the ZC sequence by a phase ramp. For a ZC sequence this is equivalent to a **cyclic shift** by a multiple of $u^{-1} \bmod L_{RA}$: spurious peaks appear in other windows. The **restricted sets** (A, B) of Table 6.3.3.1-5 avoid the affected shifts; format 3 uses 5 kHz spacing.
- **Collisions**: two UEs that choose the same preamble in the same occasion are seen as one (possibly with two peaks in one window). Contention resolution (Msg3/Msg4) sorts them out.
- **Near–far**: a strong UE on another root raises the floor ($-29$ dB) for every weaker UE. Open-loop power control and power ramping limit the dynamic range.

---

## Lab session 3

In `lab/lab3_prach.ipynb` you will:

- **Part A**: compute the format-0 numerology; generate ZC sequences and check their correlation properties; build the PRACH transmitter (shift, DFT, mapping, 49152-point IDFT, CP); study its spectrum and PAPR.
- **Part B**: simulate three UEs at different distances through TDL-A channels (`dclab.py`); build the receiver (DFT, correlation per root, 1024-point IDFT); detect the preambles; estimate delays and timing-advance commands.
- **Part C**: decode an **unknown** PRACH occasion (`data/prach_rx.npy`); choose the detection threshold for $P_{fa} = 10^{-3}$; see what happens beyond the cyclic-shift window; optionally, measure the detection probability vs SNR in AWGN and Rayleigh fading.

References: TS 38.211 §5.3.2, §6.3.3 · TS 38.213 §4.2, §8 · TS 38.321 §5.1 (free on 3gpp.org)
