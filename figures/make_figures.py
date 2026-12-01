#!/usr/bin/env python3
"""Figures for the EURECOM DigiCom lecture notes.

All figures are drawn from scratch (no 3GPP/ETSI artwork is reproduced);
numerical details follow the cited TS 38.xxx clauses.

Usage:
    python3 make_figures.py              # writes <name>.svg next to this file
    python3 make_figures.py --png DIR    # additionally writes PNG previews to DIR
"""
import argparse
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Ellipse, FancyBboxPatch, Polygon, Rectangle

# --------------------------------------------------------------------------
# Shared style
# --------------------------------------------------------------------------
FS = 11            # base font size
FS_S = 9           # small annotations
plt.rcParams.update({
    "font.size": FS,
    "font.family": "DejaVu Sans",
    "mathtext.fontset": "dejavusans",
    "svg.fonttype": "none",
    "svg.hashsalt": "digicom",      # stable element ids: regenerating gives identical files
    "figure.facecolor": "white",
    "savefig.facecolor": "white",
    "axes.facecolor": "white",
})

INK = "#222222"      # text / outlines
GREY = "#8A8A8A"     # neutral
LIGHT = "#EDEDED"    # neutral fill
C = {
    "dl": "#3A76AF",      # downlink (generic)
    "pdcch": "#2F5F8A",   # PDCCH / CORESET
    "pdcch_l": "#BFD4EA",
    "pdsch": "#9CC3E6",   # PDSCH / data
    "pusch": "#6AAB5C",   # PUSCH
    "ul": "#6AAB5C",      # uplink (generic)
    "ul_l": "#CBE5C4",
    "guard": "#D5D5D5",   # guard / unused
    "ssb": "#E8A33D",     # SS/PBCH block
    "pss": "#D35F3A",
    "sss": "#9C6BB0",
    "pbch": "#F5CF7A",
    "dmrs": "#3B3B7A",
    "accent": "#C0392B",  # warnings / highlights
}
BEAMS = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728",
         "#9467bd", "#8c564b", "#e377c2", "#17becf"]

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
PNG_DIR = None


# --------------------------------------------------------------------------
# Drawing helpers (canvas units: 1 unit = 0.1 inch)
# --------------------------------------------------------------------------
def canvas(w, h, y0=0.0):
    fig = plt.figure(figsize=(w, h))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w * 10)
    ax.set_ylim(y0, y0 + h * 10)
    ax.axis("off")
    return fig, ax


def save(fig, name):
    fig.savefig(os.path.join(OUT_DIR, name + ".svg"),
                bbox_inches="tight", pad_inches=0.08, metadata={"Date": None})
    if PNG_DIR:
        fig.savefig(os.path.join(PNG_DIR, name + ".png"), dpi=110,
                    bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)


def box(ax, x, y, w, h, text="", fc="white", ec=INK, lw=1.0, ls="-",
        fs=None, tc=INK, weight="normal", rounded=False, z=2, alpha=1.0,
        hatch=None):
    if rounded:
        p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.8",
                           fc=fc, ec=ec, lw=lw, ls=ls, zorder=z, alpha=alpha,
                           hatch=hatch)
    else:
        p = Rectangle((x, y), w, h, fc=fc, ec=ec, lw=lw, ls=ls, zorder=z,
                      alpha=alpha, hatch=hatch)
    ax.add_patch(p)
    if text:
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
                fontsize=fs or FS, color=tc, weight=weight, zorder=z + 1,
                linespacing=1.25)
    return p


def arrow(ax, x0, y0, x1, y1, color=INK, lw=1.2, style="-|>", ls="-",
          ms=12, z=4):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0), zorder=z,
                arrowprops=dict(arrowstyle=style, color=color, lw=lw,
                                linestyle=ls, shrinkA=0, shrinkB=0,
                                mutation_scale=ms))


def polyarrow(ax, pts, color=INK, lw=1.2, ms=12):
    """Elbow connector through pts, arrow head at the end."""
    xs, ys = zip(*pts[:-1])
    ax.plot(xs, ys, color=color, lw=lw, zorder=4, solid_capstyle="butt")
    arrow(ax, *pts[-2], *pts[-1], color=color, lw=lw, ms=ms)


def dim(ax, x0, x1, y, text="", fs=None, color=INK, below=False, off=0.5,
        ha="center", tx=None):
    """Horizontal dimension arrow with label."""
    arrow(ax, x0, y, x1, y, style="<|-|>", color=color, lw=1.0, ms=8)
    if text:
        ax.text((x0 + x1) / 2 if tx is None else tx,
                y - off if below else y + off, text, ha=ha,
                va="top" if below else "bottom", fontsize=fs or FS_S,
                color=color)


def vdim(ax, y0, y1, x, text="", fs=None, color=INK, left=False, off=0.6):
    arrow(ax, x, y0, x, y1, style="<|-|>", color=color, lw=1.0, ms=8)
    if text:
        ax.text(x - off if left else x + off, (y0 + y1) / 2, text,
                ha="right" if left else "left", va="center",
                fontsize=fs or FS_S, color=color)


def vline(ax, x, y0, y1, color=GREY, ls="--", lw=0.9, z=1):
    ax.plot([x, x], [y0, y1], color=color, ls=ls, lw=lw, zorder=z)


def zoom(ax, a0, a1, b0, b1, color=GREY):
    """Dashed zoom lines from segment a (x0,x1 at y) to segment b."""
    ax.plot([a0[0], b0[0]], [a0[1], b0[1]], color=color, ls=":", lw=1)
    ax.plot([a1[0], b1[0]], [a1[1], b1[1]], color=color, ls=":", lw=1)


def lighten(col, f=0.55):
    c = np.array(matplotlib.colors.to_rgb(col))
    return tuple(c + (1 - c) * f)


# --------------------------------------------------------------------------
# Random-access procedure and timing advance (shared with the MobSys notes)
# --------------------------------------------------------------------------
def ra_procedure():
    fig, ax = canvas(10, 6.8)
    ue, gnb = 16.0, 86.0
    top = 63.0
    box(ax, ue - 6, top, 12, 4.5, "UE", fc=lighten(C["ul"], 0.5),
        weight="bold", rounded=True)
    box(ax, gnb - 6, top, 12, 4.5, "gNB", fc=lighten(C["dl"], 0.5),
        weight="bold", rounded=True)
    vline(ax, ue, 2, top, color=INK, ls="-", lw=1)
    vline(ax, gnb, 2, top, color=INK, ls="-", lw=1)

    def msg(y, frm, title, sub, col, dy=2.0, ls="-"):
        x0, x1 = (ue, gnb) if frm == "ue" else (gnb, ue)
        arrow(ax, x0, y, x1, y - dy, color=col, lw=1.8, ls=ls)
        xm = (ue + gnb) / 2
        ax.text(xm, y + 0.3, title, ha="center", va="bottom", weight="bold",
                fontsize=FS, color=INK)
        if sub:
            ax.text(xm, y - dy - 0.6, sub, ha="center", va="top",
                    fontsize=FS_S, color=INK, linespacing=1.3)

    msg(59.0, "gnb", "SSB burst + SIB1 (RACH-ConfigCommon)", "", GREY, ls="--",
        dy=1.5)
    ax.text(ue - 1, 55.0, "select best SSB\n(SS-RSRP) → preamble\n+ RACH occasion",
            ha="right", va="center", fontsize=FS_S, color=INK)
    msg(52.0, "ue", "Msg1: PRACH preamble",
        "RACH occasion associated with the selected SSB; "
        "RA-RNTI derived from its time/frequency position", C["ul"])
    msg(43.0, "gnb", "Msg2: Random Access Response (RAR)",
        "PDCCH: DCI 1_0 with CRC scrambled by RA-RNTI  +  PDSCH (MAC RAR):\n"
        "RAPID, Timing Advance command, UL grant, TC-RNTI", C["dl"])
    msg(32.0, "ue", "Msg3: PUSCH — RRCSetupRequest",
        "scheduled by the RAR UL grant, sent with the TA applied; "
        "carries the UE identity\n(retransmissions: DCI 0_0 scrambled by TC-RNTI)",
        C["pusch"])
    msg(21.0, "gnb", "Msg4: PDCCH (TC-RNTI) + PDSCH",
        "UE Contention Resolution Identity MAC CE + RRCSetup", C["dl"])
    msg(12.0, "ue", "HARQ-ACK on PUCCH",
        "contention resolved → TC-RNTI becomes the C-RNTI", C["ul"])
    # timers on UE side
    def bracket(y0, y1, x, text):
        ax.plot([x + 1, x, x, x + 1], [y0, y0, y1, y1], color=C["accent"],
                lw=1.3)
        ax.text(x - 0.8, (y0 + y1) / 2, text, ha="right", va="center",
                fontsize=FS_S, color=C["accent"])
    bracket(48.5, 40.5, ue - 2.5, "ra-Response-\nWindow")
    bracket(29.5, 18.5, ue - 2.5, "ra-Contention-\nResolutionTimer")
    ax.text((ue + gnb) / 2, 3.0, "4-step contention-based random access "
            "(TS 38.321 §5.1, TS 38.213 §8)", ha="center", fontsize=FS_S,
            color=GREY)
    save(fig, "ra_procedure")


# --------------------------------------------------------------------------

def timing_advance():
    fig, ax = canvas(10, 7.6)
    # ---- (a) frame timing
    ax.text(1, 74, "(a) Uplink frame i is sent T_TA before downlink frame i "
            "as received by the UE", fontsize=FS, weight="bold", va="center")
    rows = [("gNB DL TX", 64.0, "dl", 35.0),
            ("UE DL RX", 55.5, "dl", 40.0),
            ("UE UL TX", 47.0, "ul", 26.0),
            ("gNB UL RX", 38.5, "ul", 31.0)]
    h, fw = 4.5, 50.0
    for name, y, k, s in rows:
        ax.text(17, y + h / 2, name, ha="right", va="center", fontsize=FS_S + 1)
        col = C["dl"] if k == "dl" else C["ul"]
        box(ax, 18, y, s - 18, h, fc=LIGHT, ec=GREY, lw=0.6)
        box(ax, s, y, fw, h, f"{'DL' if k == 'dl' else 'UL'} frame i",
            fc=lighten(col, 0.55), ec=INK, fs=FS_S + 0.5)
        box(ax, s + fw, y, 98 - s - fw, h, fc=LIGHT, ec=GREY, lw=0.6)
    vline(ax, 35, 36.5, 70, color=C["dl"])
    vline(ax, 40, 46, 61.5, color=C["dl"])
    dim(ax, 35, 40, 62.0, "", fs=FS_S)
    ax.text(41, 62.0, r"$T_p$ (propagation)", fontsize=FS_S, va="center")
    dim(ax, 26, 40, 45.4, "", fs=FS_S)
    ax.text(41, 45.4, r"$T_{TA} = (N_{TA} + N_{TA,offset})\,T_c$  "
            r"$\approx 2T_p + N_{TA,offset}T_c$", fontsize=FS_S + 0.5,
            va="center")
    dim(ax, 31, 35, 36.9, "", fs=FS_S)
    ax.text(36, 36.9, r"$N_{TA,offset}\,T_c$ (TX/RX switching margin, "
            r"e.g. 25600 $T_c$ ≈ 13 µs in FR1 TDD)", fontsize=FS_S,
            va="center")
    ax.text(98, 32.6, r"$T_c$ = 1/(480 kHz · 4096) ≈ 0.509 ns;  RAR TA "
            r"command $T_A$ = 0…3846 → $N_{TA} = T_A \cdot 16 \cdot 64 / 2^{\mu}$",
            ha="right", fontsize=FS_S, color=GREY, va="center")
    # ---- (b) CP and multi-UE alignment
    ax.text(1, 28.0, "(b) Several UEs received at the gNB in one FFT window",
            fontsize=FS, weight="bold", va="center")
    cp, tu = 3.0, 16.0
    T = cp + tu
    x0 = 22.0
    ues = [("UE 1", 0.0), ("UE 2", 1.2), ("UE 3", 2.4), ("UE 4", 4.8)]
    hb = 3.4
    ys = [19.5, 14.5, 9.5, 4.5]
    w0, w1 = x0 + T + cp, x0 + T + cp + tu
    for (name, d), y in zip(ues, ys):
        late = d > cp
        col = C["accent"] if late else C["ul"]
        ax.text(x0 - 3, y + hb / 2, name, ha="right", va="center",
                fontsize=FS_S + 1)
        for j, lab in enumerate(["k−1", "k", "k+1"]):
            xs = x0 + d + j * T
            box(ax, xs, y, cp, hb, fc=GREY, ec=INK, lw=0.6)
            box(ax, xs + cp, y, tu, hb, lab,
                fc=lighten(col, 0.35 if j == 1 else 0.7), ec=INK, lw=0.6,
                fs=FS_S)
        if late:
            ov = x0 + d + T - w0
            box(ax, w0, y - 0.4, ov, hb + 0.8, fc="none", ec=C["accent"],
                lw=1.8, z=6)
            ax.text(85.5, y + hb / 2, "delay > CP:\nISI from symbol k−1",
                    ha="left", va="center",
                    fontsize=FS_S, color=C["accent"])
        else:
            ax.text(85.5, y + hb / 2,
                    "aligned" if d == 0 else "delay < CP:\nphase ramp only",
                    ha="left", va="center", fontsize=FS_S, color=INK)
    box(ax, w0, 3.4, tu, 21.5, fc="none", ec=C["dl"], lw=1.6, ls="--", z=7)
    ax.text((w0 + w1) / 2, 25.3, "gNB FFT window, symbol k", ha="center",
            va="bottom", fontsize=FS_S, color=C["dl"])
    dim(ax, x0 + T, x0 + T + cp, 23.6, "CP", fs=FS_S)
    ax.text(1, 1.0, "Within the FFT window each in-time UE contributes one "
            "cyclically shifted copy of a single symbol → subcarriers stay "
            "orthogonal.", fontsize=FS_S, color=GREY, va="center")
    save(fig, "timing_advance")


# --------------------------------------------------------------------------
# PRACH, format 0 at 61.44 Ms/s (DigiCom Lab 3)
# --------------------------------------------------------------------------
L_RA, NFFT, NCP, FS_HZ = 839, 49152, 6336, 61.44e6


def _zc(u, L=L_RA):
    i = np.arange(L)
    return np.exp(-1j * np.pi * u * i * (i + 1) / L)


def _prach(u, v, ncs, kfirst=-(L_RA // 2), cp=True):
    X = np.zeros(NFFT, complex)
    X[(kfirst + np.arange(L_RA)) % NFFT] = np.fft.fft(np.roll(_zc(u), -v * ncs))
    x = np.fft.ifft(X)
    x = np.concatenate([x[-NCP:], x]) if cp else x
    return x / np.sqrt(np.mean(np.abs(x) ** 2))


def _plain(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.tick_params(labelsize=FS_S)


def prach_tx():
    fig, ax = canvas(10, 4.7, y0=6.5)
    h = 9.0
    y1, y2 = 40.0, 15.0
    w1 = 27.0
    xs1 = [3.0, 36.5, 70.0]
    b1 = [("Zadoff–Chu root sequence\n"
           r"$x_u(i)=e^{-j\pi u i(i+1)/L_{RA}}$"),
          ("Cyclic shift\n"
           r"$x_{u,v}(n)=x_u((n+C_v) \,\mathrm{mod}\, L_{RA})$"),
          ("DFT (839 points)\n"
           r"$y_{u,v}(k)=\sum_n x_{u,v}(n)\,e^{-j2\pi kn/L_{RA}}$")]
    n1 = ["u: physical root from the logical index\n(prach-RootSequenceIndex, "
          "TS 38.211\nTable 6.3.3.1-3), $L_{RA}$ = 839 (prime)",
          r"$C_v = v\,N_{CS}$, $v = 0 \ldots \lfloor L_{RA}/N_{CS} \rfloor - 1$;"
          "\npreamble index 0…63 → (root, v);\n"
          r"$N_{CS}$ from zeroCorrelationZoneConfig",
          "DFT-precoding (SC-FDMA): sequence\ndefined in time, moved to "
          "frequency"]
    for i, x in enumerate(xs1):
        box(ax, x, y1, w1, h, b1[i], fc=lighten(C["ul"], 0.6), rounded=True,
            fs=FS_S + 0.5)
        ax.text(x + w1 / 2, y1 - 0.8, n1[i], ha="center", va="top",
                fontsize=FS_S - 0.5, color=GREY, linespacing=1.3)
        if i < 2:
            arrow(ax, x + w1, y1 + h / 2, xs1[i + 1], y1 + h / 2)
    w2 = 19.0
    xs2 = [3.0, 27.0, 51.0, 75.0]
    b2 = ["Subcarrier\nmapping", "IDFT\n49152 points", "Cyclic prefix\n6336 samples",
          "to RF"]
    n2 = ["839 consecutive subcarriers\nof 1.25 kHz, from $k_{first}$\n"
          "(msg1-FrequencyStart, $\\bar{k}$)",
          "one OFDM symbol of 800 µs\n(1/1.25 kHz) at 61.44 Ms/s",
          "103 µs; then a guard\ntime of 97 µs (no signal)\nto the end of the subframe",
          "transmit power from\nthe ramping procedure"]
    for i, x in enumerate(xs2):
        box(ax, x, y2, w2, h, b2[i],
            fc=LIGHT if i == 3 else lighten(C["ul"], 0.6), rounded=True,
            fs=FS_S + 1)
        ax.text(x + w2 / 2, y2 - 0.8, n2[i], ha="center", va="top",
                fontsize=FS_S - 0.5, color=GREY, linespacing=1.3)
        if i < 3:
            arrow(ax, x + w2, y2 + h / 2, xs2[i + 1], y2 + h / 2)
    polyarrow(ax, [(xs1[2] + w1 / 2 + 6, y1), (xs1[2] + w1 / 2 + 6, 28.0),
                   (xs2[0] + w2 / 2, 28.0), (xs2[0] + w2 / 2, y2 + h)])
    ax.text(3.0, 52.0, "Format 0 at 61.44 Ms/s. 64 preambles per occasion: "
            "increasing cyclic shift of a root first, then the next logical root",
            fontsize=FS_S, color=INK)
    save(fig, "prach_tx")


def prach_format0():
    fig, ax = canvas(10, 4.6)
    x0, sc = 14.0, 0.082            # canvas units per µs (1000 µs = 82 units)
    cp, seq, gt = 103.125, 800.0, 96.875

    def X(t):
        return x0 + t * sc

    ax.text(1, 43.5, "Format 0 in one 1 ms subframe (gNB time reference)",
            fontsize=FS, weight="bold", va="center")
    rows = [("UE TX", 33.0, 0.0, "sent aligned to the DL timing it receives"),
            ("gNB RX,\nUE close", 23.0, 2.0, ""),
            ("gNB RX,\nUE at d", 13.0, 60.0, "")]
    hh = 5.0
    for name, y, d, note in rows:
        ax.text(x0 - 1.5, y + hh / 2, name, ha="right", va="center",
                fontsize=FS_S + 0.5)
        box(ax, X(0), y, X(1000) - X(0), hh, fc="white", ec=GREY, lw=0.6)
        box(ax, X(d), y, cp * sc, hh, "CP", fc=GREY, ec=INK, lw=0.6, fs=FS_S,
            tc="white")
        box(ax, X(d + cp), y, seq * sc, hh, "ZC sequence, 800 µs",
            fc=lighten(C["ul"], 0.45), ec=INK, lw=0.6, fs=FS_S)
        if d == 0:
            box(ax, X(cp + seq), y, gt * sc, hh, "GT", fc=LIGHT, ec=GREY,
                lw=0.6, fs=FS_S, hatch="///")
    # gNB DFT window
    box(ax, X(cp), 11.5, seq * sc, 18.0, fc="none", ec=C["dl"], lw=1.6,
        ls="--", z=7)
    ax.text(X(cp + seq / 2), 30.0, "gNB DFT window (49152 samples)", ha="center",
            va="bottom", fontsize=FS_S, color=C["dl"])
    dim(ax, X(0), X(60), 11.0, "", fs=FS_S)
    ax.text(X(62), 10.4, r"round trip $2d/c$ < CP and < GT", fontsize=FS_S,
            va="top", color=INK)
    dim(ax, X(0), X(cp), 39.5, "103.1 µs", fs=FS_S)
    dim(ax, X(cp), X(cp + seq), 39.5, "800 µs = 1 / 1.25 kHz", fs=FS_S)
    dim(ax, X(cp + seq), X(1000), 39.5, "96.9 µs", fs=FS_S)
    ax.text(1, 3.0, "Inside the DFT window every UE contributes a cyclic shift of "
            "its sequence, delayed by its round trip: the delay can be measured.\n"
            "No energy leaks into the next subframe while 2d/c < GT (d < 14.5 km).",
            fontsize=FS_S, color=GREY, va="center")
    save(fig, "prach_format0")


def zc_correlation():
    x1, x2 = _zc(129), _zc(140)
    auto = np.abs(np.fft.ifft(np.fft.fft(x1) * np.conj(np.fft.fft(x1))))
    cross = np.abs(np.fft.ifft(np.fft.fft(x1) * np.conj(np.fft.fft(x2))))
    fig, axs = plt.subplots(1, 3, figsize=(10, 2.9))
    i = np.arange(60)
    axs[0].plot(i, x1.real[:60], "-o", ms=2.5, lw=0.8, color=C["dl"], label="Re")
    axs[0].plot(i, x1.imag[:60], "-o", ms=2.5, lw=0.8, color=C["ul"], label="Im")
    axs[0].set_title(r"$x_{129}(i)$, first 60 samples ($|x|=1$)", fontsize=FS_S + 1)
    axs[0].legend(fontsize=FS_S, loc="upper center", ncol=2, bbox_to_anchor=(0.5, 1.0),
                  framealpha=1)
    axs[0].set_ylim(-1.2, 1.7)
    axs[1].plot(auto, color=INK, lw=1.2)
    axs[1].set_xlim(-25, 840)
    axs[1].set_title("periodic autocorrelation", fontsize=FS_S + 1)
    axs[1].text(30, 700, "839 at lag 0,\n0 elsewhere", fontsize=FS_S)
    axs[2].plot(cross, color=C["accent"], lw=1)
    axs[2].set_ylim(0, 40)
    axs[2].set_title(r"cross-correlation $x_{129}$, $x_{140}$", fontsize=FS_S + 1)
    axs[2].text(30, 32, r"$\sqrt{839} \approx 29$ at every lag", fontsize=FS_S)
    for a in axs:
        _plain(a)
    for a in axs[1:]:
        a.set_xlabel("lag", fontsize=FS_S)
    fig.tight_layout()
    save(fig, "zc_correlation")


def prach_spectrum():
    s = _prach(129, 0, 26)
    S = np.fft.fftshift(np.fft.fft(s, 4 * NFFT))
    f = np.fft.fftshift(np.fft.fftfreq(4 * NFFT, 1 / FS_HZ)) / 1e3
    P = 20 * np.log10(np.abs(S) + 1e-12)
    P -= np.median(P[np.abs(f) < 400])
    fig, ax = plt.subplots(figsize=(10, 3.4))
    for k in range(-4, 4):                      # 30 kHz RBs, 3 centred on the carrier
        lo = -540 + (k + 1) * 360
        prach_rb = -1 <= k <= 1
        ax.axvspan(lo, lo + 360, color=lighten(C["ul"] if prach_rb else C["pdsch"],
                                               0.75 if prach_rb else 0.7), zorder=0)
        ax.axvline(lo, color="white", lw=2, zorder=1)
    ax.plot(f, P, lw=0.5, color=INK, zorder=2)
    ax.set_xlim(-1300, 1300)
    ax.set_ylim(-55, 12)
    ax.set_xlabel("frequency offset from the carrier [kHz]", fontsize=FS_S + 1)
    ax.set_ylabel("dB", fontsize=FS_S + 1)
    ax.text(0, 8, "PRACH: 839 × 1.25 kHz = 1048.75 kHz", ha="center", fontsize=FS_S)
    for xc in (-900, 900):
        ax.text(xc, 4, "PUSCH RB\n12 × 30 kHz", ha="center", fontsize=FS_S, color=C["dl"])
    ax.text(0, -22, "3 RBs reserved for the PRACH (1080 kHz):\n25 subcarriers "
            "of 1.25 kHz left empty as guard", ha="center", va="center", fontsize=FS_S,
            color=INK, zorder=3, bbox=dict(fc="white", ec="none", alpha=0.85))
    _plain(ax)
    fig.tight_layout()
    save(fig, "prach_spectrum")


def papr_ccdf():
    rng = np.random.default_rng(7)
    zc = np.concatenate([np.abs(_prach(u, v, 26, cp=False)) ** 2
                         for u in (129, 710, 140, 699) for v in (0, 7, 19)])
    ofdm = []
    for _ in range(12):
        q = (rng.choice([-1, 1], L_RA) + 1j * rng.choice([-1, 1], L_RA)) / np.sqrt(2)
        X = np.zeros(NFFT, complex)
        X[(-(L_RA // 2) + np.arange(L_RA)) % NFFT] = q
        x = np.fft.ifft(X)
        ofdm.append(np.abs(x) ** 2 / np.mean(np.abs(x) ** 2))
    ofdm = np.concatenate(ofdm)
    th = np.linspace(0, 12, 200)
    fig, ax = plt.subplots(figsize=(6.5, 3.6))
    for p, lab, col in ((zc, "PRACH (Zadoff–Chu, DFT-precoded)", C["ul"]),
                        (ofdm, "OFDM, 839 QPSK subcarriers", C["dl"])):
        ccdf = [(10 * np.log10(p / p.mean()) > t).mean() for t in th]
        ax.semilogy(th, np.maximum(ccdf, 1e-7), lw=1.8, color=col, label=lab)
    ax.set_ylim(1e-5, 1.2)
    ax.set_xlabel("instantaneous power / mean power [dB]", fontsize=FS_S + 1)
    ax.set_ylabel("probability of exceeding", fontsize=FS_S + 1)
    ax.grid(True, which="both", lw=0.3)
    ax.legend(fontsize=FS_S)
    _plain(ax)
    fig.tight_layout()
    save(fig, "papr_ccdf")


def prach_rx():
    fig = plt.figure(figsize=(10, 6.0))
    ax = fig.add_axes([0, 0.64, 1, 0.34])
    ax.set_xlim(0, 100)
    ax.set_ylim(5, 27.3)
    ax.axis("off")
    labels = ["Remove CP\n(6336)", "DFT\n49152", "Extract the\n839 PRACH\nsubcarriers",
              r"$\times\ Y_u^*(k)$" + "\n(root u, freq.\ndomain)",
              "zero-pad,\nIDFT 1024", "|·|²: power\ndelay profile",
              "Threshold,\npeak per\nwindow"]
    w, g = 12.2, 2.2
    y, h = 9.5, 11.0
    for i, t in enumerate(labels):
        x = 1.0 + i * (w + g)
        box(ax, x, y, w, h, t, fc=LIGHT if i == 6 else lighten(C["dl"], 0.75),
            rounded=True, fs=FS_S)
        if i < 6:
            arrow(ax, x + w, y + h / 2, x + w + g, y + h / 2, ms=9)
    ax.text(50, y + h + 1.0, "gNB PRACH receiver: one DFT, then one correlator "
            "per root u of the cell", ha="center", va="bottom",
            fontsize=FS, weight="bold")
    ax.text(50, y - 1.2, "product with the conjugate root in frequency = circular "
            "correlation with the root (shift 0); 1 output bin = 839/1024 ZC "
            "samples = 48 samples at 61.44 Ms/s", ha="center", va="top",
            fontsize=FS_S - 0.5, color=GREY)

    ncs, u, nid = 119, 129, 1024
    rng = np.random.default_rng(3)
    ues = [(0, 25.0, 1.0), (2, 70.0, 0.7), (5, 33.0, 0.5)]    # (v, delay [ZC samples], amp)
    r = np.zeros(NFFT + NCP, complex)
    for v, d, a in ues:
        D = int(round(d * NFFT / L_RA))
        r[D:] += a * _prach(u, v, ncs)[:NFFT + NCP - D]
    r += 0.35 * (rng.standard_normal(r.size) + 1j * rng.standard_normal(r.size))
    R = np.fft.fft(r[NCP:])[(-(L_RA // 2) + np.arange(L_RA)) % NFFT]
    Z = np.zeros(nid, complex)
    Z[:L_RA] = R * np.conj(np.fft.fft(_zc(u)))
    pdp = np.abs(np.fft.ifft(Z)) ** 2
    pdp /= pdp.max()
    bx = fig.add_axes([0.07, 0.1, 0.9, 0.5])
    sc = nid / L_RA
    for v in range(L_RA // ncs):
        s0 = ((-v * ncs) % L_RA) * sc
        bx.axvspan(s0, s0 + ncs * sc, color=lighten(BEAMS[v], 0.78), zorder=0)
        bx.text(s0 + ncs * sc / 2, 1.12, f"v = {v}", ha="center", va="bottom",
                fontsize=FS_S, color=BEAMS[v])
    bx.plot(np.arange(nid), pdp, color=INK, lw=0.8)
    thr = 0.2
    bx.axhline(thr, color=C["accent"], ls="--", lw=1)
    bx.text(5, thr + 0.02, "threshold", ha="left", va="bottom", fontsize=FS_S,
            color=C["accent"])
    for v, d, a in ues:
        s0 = ((-v * ncs) % L_RA) * sc
        k = int(np.argmax(pdp[int(s0):int(s0 + ncs * sc)])) + int(s0)
        bx.annotate("", xy=(k, pdp[k] + 0.04), xytext=(s0, pdp[k] + 0.04),
                    arrowprops=dict(arrowstyle="<|-|>", lw=0.9, color=INK,
                                    mutation_scale=8))
        bx.text(k + 6, min(pdp[k] + 0.04, 0.95), f"v = {v}: delay\n{d:.0f} ZC samples",
                fontsize=FS_S - 0.5, va="center")
    bx.set_xlim(0, nid)
    bx.set_ylim(0, 1.3)
    bx.set_yticks([0, 0.5, 1])
    bx.set_xlabel(r"lag (1024-point IDFT bin);  example with $N_{CS}$ = 119 "
                  "(7 shifts), 3 UEs on root 129", fontsize=FS_S + 1)
    bx.set_ylabel("normalised power", fontsize=FS_S + 1)
    _plain(bx)
    fig.text(0.07, 0.005, r"Shift v appears at lag $(D - C_v) \,\mathrm{mod}\, "
             r"L_{RA}$: windows in decreasing order of v; window → preamble, "
             "position in the window → round-trip delay D → timing advance.",
             fontsize=FS_S, color=GREY)
    save(fig, "prach_rx")


def detection_performance():
    from scipy import stats
    from scipy.special import gammaincc, gammainc
    nlag, pfa = 1024, 1e-3
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.6))
    g_db = np.linspace(8, 16, 200)
    for n, col in ((1, C["dl"]), (2, C["ul"])):
        p = np.minimum(1, nlag * gammaincc(n, 10 ** (g_db / 10)))
        axs[0].semilogy(g_db, p, color=col, lw=1.8,
                        label=f"{n} RX antenna{'s' if n > 1 else ''}")
    axs[0].axhline(pfa, color=GREY, ls=":", lw=1)
    axs[0].axvline(10 * np.log10(np.log(nlag / pfa)), color=C["dl"], ls="--", lw=0.8)
    axs[0].text(11.55, 0.2, "11.4 dB", fontsize=FS_S, color=C["dl"])
    axs[0].set_ylim(1e-5, 1.5)
    axs[0].set_xlabel(r"threshold $\gamma$ / mean noise power per antenna [dB]",
                      fontsize=FS_S + 1)
    axs[0].set_ylabel("false alarm per root", fontsize=FS_S + 1)
    axs[0].set_title(r"noise only: $P_{fa} \approx 1024\, P(|c|^2 > \gamma)$",
                     fontsize=FS_S + 1)
    axs[0].legend(fontsize=FS_S)

    snr = np.linspace(-30, 6, 300)
    gbar = L_RA * 10 ** (snr / 10)
    for n, col in ((1, C["dl"]), (2, C["ul"])):
        lo, hi = 0.0, 100.0
        for _ in range(100):           # threshold for P_fa = 1e-3 with n antennas
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if nlag * gammaincc(n, mid) > pfa else (lo, mid)
        gam = hi
        awgn = stats.ncx2.cdf(2 * gam, 2 * n, 2 * n * gbar)
        ray = gammainc(n, gam / (1 + gbar))
        axs[1].semilogy(snr, awgn, color=col, lw=1.8, ls="--",
                        label=f"AWGN, {n} ant.")
        axs[1].semilogy(snr, ray, color=col, lw=1.8, label=f"Rayleigh, {n} ant.")
    axs[1].text(-29, 2e-3, "Rayleigh 1 ant.: slope 1/SNR\n2 antennas: 1/SNR²",
                fontsize=FS_S - 0.5, color=INK)
    axs[1].set_ylim(1e-3, 1.2)
    axs[1].set_xlim(-30, 6)
    axs[1].set_xlabel("SNR in the PRACH band [dB]", fontsize=FS_S + 1)
    axs[1].set_ylabel("missed detection", fontsize=FS_S + 1)
    axs[1].set_title(r"$P_{fa} = 10^{-3}$, mean peak $= 839 \times$ SNR",
                     fontsize=FS_S + 1)
    axs[1].legend(fontsize=FS_S - 0.5, loc="upper right")
    for a in axs:
        a.grid(True, which="both", lw=0.3)
        _plain(a)
    fig.tight_layout()
    save(fig, "detection_performance")


def main():
    global PNG_DIR
    ap = argparse.ArgumentParser()
    ap.add_argument("--png", help="also write PNG previews to this directory")
    args = ap.parse_args()
    if args.png:
        PNG_DIR = args.png
        os.makedirs(PNG_DIR, exist_ok=True)
    for f in (ra_procedure, timing_advance, prach_tx, prach_format0,
              zc_correlation, prach_spectrum, papr_ccdf, prach_rx,
              detection_performance):
        f()
        print("wrote", f.__name__ + ".svg")


if __name__ == "__main__":
    main()
