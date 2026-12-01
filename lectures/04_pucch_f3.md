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

### Part 4 — Uplink control: PUCCH format 3

Raymond Knopp, EURECOM

Lab session 4: `lab/lab4_pucch_f3.ipynb`

---

## Uplink control information (UCI)

Once connected (after random access, Part 3), a UE sends **control information** to the gNB:

- **HARQ-ACK**: one bit per downlink transport block (or code-block group), ACK or NACK. A missed NACK costs a whole transport block; a false ACK costs a useless retransmission.
- **SR** (scheduling request): "I have uplink data".
- **CSI** (channel-state information): channel quality (CQI), precoder (PMI), rank (RI), beam reports. Used by the gNB for link adaptation and MIMO.

UCI is **small** (a few to a few hundred bits), must be **very reliable** (BLER ~1 % or less, HARQ-ACK error rates down to 0.1 %), and is often sent by **cell-edge** UEs.

It travels on the **PUCCH** (Physical Uplink Control Channel), or is multiplexed onto the PUSCH when the UE also has uplink data in that slot.

---

## The five PUCCH formats (TS 38.211 §6.3.2)

| format | UCI bits | symbols | PRBs | how |
|---|---|---|---|---|
| 0 | 1–2 | 1–2 | 1 | the bits select a cyclic shift of a low-PAPR sequence (no DMRS) |
| 1 | 1–2 | 4–14 | 1 | one BPSK/QPSK symbol × sequence, time-domain OCC; several UEs per PRB |
| 2 | > 2 | 1–2 | 1–16 | OFDM, QPSK, DMRS on 1 subcarrier in 3 |
| **3** | **> 2** | **4–14** | **1–16** | **DFT-s-OFDM, π/2-BPSK or QPSK, DMRS symbols** |
| 4 | > 2 | 4–14 | 1 | as format 3 with pre-DFT spreading: 2–4 UEs share a PRB |

- *Short* formats (0, 2) fit at the end of a slot, e.g. after the downlink part in TDD. *Long* formats (1, 3, 4) collect energy over many symbols for coverage.
- Format 3 is the workhorse for **larger payloads at the cell edge**: CSI reports, many HARQ-ACK bits with carrier aggregation.
- $K$ = 3–11 bits: **Reed–Muller** block code (this lab). $K \ge 12$: CRC + **polar** code.

---

## Format 3 configuration (RRC `PUCCH-Resource`)

- `startingPRB`, `nrofPRBs` (1–16, of the form $2^a 3^b 5^c$ for the DFT), `nrofSymbols` (4–14), `startingSymbolIndex`.
- `intraSlotFrequencyHopping` + `secondHopPRB`: the first $\lfloor N_{\mathrm{symb}}/2 \rfloor$ symbols in one PRB, the rest in another. Usually the PUCCH sits at **both edges** of the carrier: frequency diversity, and PUSCH keeps a contiguous band in the middle.
- `pi2BPSK` (otherwise QPSK), `additionalDMRS`, `maxCodeRate`.
- Identities: the C-RNTI and `dataScramblingIdentityPUSCH` (else the cell ID) for scrambling; `hoppingId` (else the cell ID) for the DMRS sequences.

In the lab: 14 symbols, 1 PRB, hopping between PRB 0 and PRB 132 of a 133-PRB carrier (30 kHz, 61.44 Ms/s), π/2-BPSK, 2 or 4 DMRS.

---

## Transmission chain — figure

![w:1160](../figures/pucch_chain.svg)

---

## How many coded bits?

$$E = 12\, N_{\mathrm{PRB}} \cdot \big(N_{\mathrm{symb}} - N_{\mathrm{DMRS}}\big) \cdot Q_m$$

- $Q_m$ = 1 for π/2-BPSK, 2 for QPSK.
- 14 symbols, 1 PRB, 2 DMRS symbols: $12 \cdot 12 = 144$ REs, so $E$ = 144 (π/2-BPSK) or 288 (QPSK).
- With 4 DMRS symbols: 120 REs, $E$ = 120 or 240.
- $K = 11$ bits in $E = 144$: code rate **0.076**. Each information bit is spread over ~13 coded bits: a large coding gain, affordable because UCI is small.
- The UE checks that $K/E$ stays below `maxCodeRate`; if not, it drops part of the CSI.

---

## Reed–Muller (32, K) code (TS 38.212 §5.3.3.3)

$$c_i = \Big(\sum_{n=0}^{K-1} a_n\, M_{i,n}\Big) \bmod 2, \qquad i = 0, \ldots, 31$$

- $M_{i,n}$: 11 basis sequences of length 32 (Table 5.3.3.3-1, in `dclab.RM_BASIS`). The same code is used for LTE CQI on PUSCH.
- Columns 0–5 generate the first-order Reed–Muller code **RM(1,5)**, $[32, 6, 16]$: the rows of a 32 × 32 Hadamard matrix and their complements. Columns 6–10 add codewords.

| $K$ | 3–6 | 7–10 | 11 |
|---|---|---|---|
| $d_{\min}$ | 16 | 12 | 10 |

- **Rate matching** is a circular repetition: $f_i = c_{i \bmod 32}$, $i = 0, \ldots, E-1$ (4.5 repetitions for $E = 144$).
- A block code with $2^K \le 2048$ codewords can be decoded by **exhaustive ML search**, or with a **fast Hadamard transform** (RM(1,5) part).

---

## Scrambling and π/2-BPSK

**Scrambling** (§6.3.2.6.1): $\tilde b(i) = b(i) \oplus c(i)$, with the Gold sequence $c$ (§5.2.1) initialised with $c_{\mathrm{init}} = n_{\mathrm{RNTI}} \cdot 2^{15} + n_{\mathrm{ID}}$.
- It randomises the interference: another UE's or another cell's PUCCH on the same resources looks like noise after descrambling.

**π/2-BPSK** (§5.1.1):
$$d(i) = \frac{e^{j\frac{\pi}{2}(i \bmod 2)}}{\sqrt 2}\Big[\big(1 - 2\tilde b(i)\big) + j\big(1 - 2\tilde b(i)\big)\Big]$$

- BPSK on the diagonal, rotated by 90° every other symbol: consecutive symbols differ by **±90°, never 180°**, so the single-carrier signal never goes through zero.
- Combined with DFT-precoding, this gives the lowest PAPR of all NR modulations: the cell-edge UE can transmit more average power. Rel-15 also allows the UE to add a *spectrum-shaping* filter for π/2-BPSK, transparent to the gNB.

---

## π/2-BPSK and DFT-precoding — figure

![w:1160](../figures/pi2bpsk_papr.svg)

Left: trajectories of consecutive symbols (✕ = origin). Right: one PRB, data symbols only, 2048-point IDFT. The power exceeded with probability $10^{-3}$ is ≈ 4.4 dB (π/2-BPSK + DFT), 5.8 dB (QPSK + DFT) and 7.8 dB (QPSK OFDM).

---

## DFT-precoding and resource mapping

**Transform precoding** (§6.3.2.6.4): groups of $M_{\mathrm{sc}} = 12 N_{\mathrm{PRB}}$ symbols, one group per data OFDM symbol $l$:
$$z(l M_{\mathrm{sc}} + k) = \frac{1}{\sqrt{M_{\mathrm{sc}}}} \sum_{m=0}^{M_{\mathrm{sc}}-1} d(l M_{\mathrm{sc}} + m)\, e^{-j 2\pi mk / M_{\mathrm{sc}}}$$

**Mapping** (§6.3.2.6.5): on the symbols that do not carry DMRS, first by subcarrier then by symbol, in the PRB of the current hop.

**DMRS positions** (Table 6.4.1.3.3.2-1, symbols counted from the start of the PUCCH):

| length | 4 | 5 | 6–7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 |
|---|---|---|---|---|---|---|---|---|---|---|
| no additional DMRS | 1 (0, 2 if hopping) | 0, 3 | 1, 4 | 1, 5 | 1, 6 | 2, 7 | 2, 7 | 2, 8 | 2, 9 | **3, 10** |
| additional DMRS | same | same | same | same | same | 1, 3, 6, 8 | 1, 3, 6, 9 | 1, 4, 7, 10 | 1, 4, 7, 11 | **1, 5, 8, 12** |

---

## Resource grid — figure

![w:1160](../figures/pucch_grid.svg)

Each hop contains its own DMRS: the receiver can estimate the channel of each hop separately.

---

## DMRS: low-PAPR sequences with cyclic-shift hopping

On each DMRS symbol $l$, the $12 N_{\mathrm{PRB}}$ subcarriers carry (§6.4.1.3.3.1, §5.2.2):
$$r_l(n) = e^{j\alpha_l n}\, \bar r_u(n), \qquad \bar r_u(n) = e^{j\varphi_u(n)\pi/4}\ \ (\text{length } 12: \text{Table 5.2.2.2-2, 30 groups } u)$$

- $\varphi_u(n) \in \{\pm1, \pm3\}$: QPSK-like, constant amplitude in frequency, and computer-searched for a low PAPR in time and a low cross-correlation between groups.
- **Group**: $u = n_{\mathrm{ID}}^{\mathrm{hop}} \bmod 30$ without group hopping; neighbouring cells use different groups.
- **Cyclic shift**, which changes with the symbol and the slot (§6.3.2.2.2):
$$\alpha_l = \frac{2\pi}{12}\big((m_0 + n_{\mathrm{cs}}(n_s, l)) \bmod 12\big), \qquad n_{\mathrm{cs}} = \sum_{m=0}^{7} 2^m\, c(8 \cdot 14\, n_s + 8 l + m)$$
  with $m_0 = 0$ for format 3 (format 4 uses $m_0$ to separate the UEs sharing a PRB). The hopping randomises the interference between UEs of neighbouring cells from symbol to symbol.
- The DMRS is **known** to the receiver: it is a pilot, but here it can also be treated as part of every hypothesis (next slides).

---

## The receiver: maximum likelihood

Model per hop $j$, the channel flat over the PRB and static: $\mathbf{y}_j = h_j\, \mathbf{x}_{m,j} + \mathbf{z}_j$, with $h_j \sim \mathcal{CN}(0, 1)$ unknown and $\mathbf{z}_j \sim \mathcal{CN}(\mathbf 0, N_0 \mathbf I)$.

- $\mathbf{x}_{m,j}$: **all** REs of the hop for message $m$, i.e. data **and** DMRS.
- Given $m$, $\mathbf{y}_j$ is Gaussian with covariance $N_0\mathbf I + \mathbf{x}_{m,j}\mathbf{x}_{m,j}^H$. All hypotheses have the same energy (unitary DFT of unit-modulus symbols), so
$$\hat m = \arg\max_{m \in \{0..2^K-1\}} \sum_{j} \big|\mathbf{x}_{m,j}^H\, \mathbf{y}_j\big|^2$$
- **Non-coherent**: no channel estimate; the unknown phase of $h_j$ disappears in $|\cdot|^2$. The independent hops (and antennas) add up.
- Complexity: $2^K \times$ number of REs (2048 × 168 for $K = 11$), or much less with the structure of the code.

---

## Receivers — figure

![w:1160](../figures/pucch_receivers.svg)

---

## ML vs coherent: the link with Lab 2

Split the correlation into its DMRS part $D_j$ and its data part $C_{m,j}$: $\mathbf{x}_{m,j}^H\mathbf{y}_j = D_j + C_{m,j}$.

$$\big|D_j + C_{m,j}\big|^2 = \underbrace{|D_j|^2}_{\text{same for all } m} + \underbrace{2\,\mathrm{Re}\big(D_j^*\, C_{m,j}\big)}_{\text{coherent receiver}} + \underbrace{|C_{m,j}|^2}_{\text{data-aided}}$$

- $D_j \approx N_{\mathrm{DMRS}}\, h_j$ is (proportional to) the **DMRS channel estimate**. The cross term is the matched filter with the estimated channel followed by correlation with each codeword: the **coherent** receiver.
- This is the structure of **Lab 2**: channel estimated from the PSS, then ML detection of the SSS with that estimate.
- The ML receiver adds $|C_{m,j}|^2$: each hypothesis also "estimates" the channel from its own data REs. This helps when the pilots are few or noisy (24 DMRS REs out of 168). The two receivers coincide when the DMRS energy dominates.

---

## Frequency hopping: diversity

- Without hopping, one Rayleigh gain for the whole PUCCH: a deep fade destroys the slot. $P_{\mathrm{error}} \propto 1/\mathrm{SNR}$.
- With hopping between distant PRBs (47.5 MHz apart, far beyond the coherence bandwidth), the two hops fade **independently**. The ML metric adds their energies, and an error requires both to fade: $P_{\mathrm{error}} \propto 1/\mathrm{SNR}^2$, **diversity order 2**.
- Price: each hop has half of the DMRS, so a noisier channel estimate per hop.
- More diversity: more receive antennas (sum the metrics over antennas), more PRBs.

---

## Frequency hopping: diversity — figure

![h:500](../figures/hopping_diversity.svg)

Probability that the effective channel gain falls below a level: the slope is the diversity order.

---

## How many DMRS?

- More DMRS = better channel estimate, and the channel can be **tracked in time** (2 DMRS per hop allow interpolation when the channel changes within a hop: high Doppler).
- Fewer DMRS = more data REs ($E$ = 144 instead of 120), hence more coding gain, and the ML receiver hardly needs pilots in a static channel.
- `additionalDMRS` is therefore a mobility option: useful at high speed and for long PUCCHs, a small loss for static UEs.

**Also needed in a real receiver**
- **DTX detection**: the UE may not have sent anything (missed PDCCH). The gNB compares the best metric with a threshold, as for the PRACH (Part 3).
- **Fast decoding**: correlating 32 soft values with all RM(1,5) codewords is a 32-point fast Hadamard transform. For $K > 6$, one transform per value of the extra bits.

---

## Lab session 4

In `lab/lab4_pucch_f3.ipynb` you will:

- **Part A**: compute $E$; implement the Reed–Muller encoder and find its minimum distance; implement scrambling, π/2-BPSK, DFT-precoding, the DMRS with cyclic-shift hopping, resource mapping with hopping, and OFDM modulation; compare the PAPR of π/2-BPSK, QPSK and OFDM.
- **Part B**: pass the slot through a TDL-A channel; derive and implement the **ML receiver**; implement the **coherent receiver** and relate the two (and to Lab 2); simulate the BLER with and without hopping, with 2 and 4 DMRS.
- **Part C**: decode an 8-character message sent in 8 consecutive slots (`data/pucch_rx.npy`).

References: TS 38.212 §5.3.3.3, §5.4.3, §6.3.1 · TS 38.211 §5.1.1, §5.2.1, §5.2.2, §6.3.2.2, §6.3.2.6, §6.4.1.3.3 (free on 3gpp.org)
