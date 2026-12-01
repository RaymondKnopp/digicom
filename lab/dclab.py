"""Common helpers for the DigiCom lab sessions.

They are the building blocks introduced in the OFDM primer (channel model, noise,
OFDM modulation), collected here so that each lab notebook can focus on its own
topic. Read them: nothing here is a black box.
"""

import numpy as np

FS = 61.44e6        # sampling rate used in the labs [samples/s]
C_LIGHT = 3e8       # speed of light [m/s]


# --------------------------------------------------------------------------------------
# OFDM modulation
# --------------------------------------------------------------------------------------
def map_to_fft_bins(U: np.ndarray, Nfft: int, kfirst: int = 0) -> np.ndarray:
    """Place the K values of U on subcarriers kfirst, ..., kfirst+K-1 of an Nfft-point
    grid (subcarrier 0 = carrier frequency, negative indices = below the carrier);
    the other subcarriers are 0. Returns the Nfft-point vector ready for the IDFT
    (bin k mod Nfft holds subcarrier k, no fftshift)."""
    U = np.asarray(U)
    if len(U) >= Nfft:
        raise ValueError('U must be shorter than Nfft')
    X = np.zeros(Nfft, dtype=np.complex128)
    X[(kfirst + np.arange(len(U))) % Nfft] = U
    return X


def extract_from_fft_bins(X: np.ndarray, K: int, kfirst: int = 0) -> np.ndarray:
    """Inverse of map_to_fft_bins: read subcarriers kfirst, ..., kfirst+K-1 of X."""
    return X[(kfirst + np.arange(K)) % len(X)]


def ofdm_mod(U: np.ndarray, Nfft: int = 2048, Ncp: int = 144, kfirst: int = 0) -> np.ndarray:
    """One OFDM symbol: subcarrier mapping, Nfft-point IDFT, cyclic prefix of Ncp samples."""
    x = np.fft.ifft(map_to_fft_bins(U, Nfft, kfirst))
    return np.concatenate([x[-Ncp:], x]) if Ncp > 0 else x


def papr_db(x: np.ndarray) -> float:
    """Peak-to-average power ratio of x, in dB."""
    p = np.abs(x) ** 2
    return float(10 * np.log10(p.max() / p.mean()))


# --------------------------------------------------------------------------------------
# Channel: 3GPP TDL-A (TR 38.901 Table 7.7.2-1) and noise
# --------------------------------------------------------------------------------------
_TDLA_DELAYS = np.array([
    0.0000, 0.3819, 0.4025, 0.5868, 0.4610, 0.5375, 0.6708, 0.5750,
    0.7618, 1.5375, 1.8978, 2.2242, 2.1718, 2.4942, 2.5119, 3.0582,
    4.0810, 4.4579, 4.5695, 4.7966, 5.0066, 5.3043, 9.6586])
_TDLA_POWERS_DB = np.array([
    -13.4, 0.0, -2.2, -4.0, -6.0, -8.2, -9.9, -10.5,
    -7.5, -15.9, -6.6, -16.7, -12.4, -15.2, -10.8, -11.3,
    -12.7, -16.2, -18.3, -18.9, -16.6, -19.9, -29.7])


def tdl_a_realization(ds_ns: float = 100.0, rng=None):
    """One static TDL-A realization: tap delays [ns] scaled to the RMS delay spread
    ds_ns, and complex Rayleigh tap gains with total average power 1.
    Returns (delays_ns, gains)."""
    rng = np.random.default_rng(rng)
    p = 10 ** (_TDLA_POWERS_DB / 10)
    p /= p.sum()
    g = np.sqrt(p / 2) * (rng.standard_normal(p.size) + 1j * rng.standard_normal(p.size))
    return _TDLA_DELAYS * ds_ns, g


def sampled_cir(delays_ns, gains, fs: float = FS, span: int = 8, beta: float = 8.6) -> np.ndarray:
    """Discrete-time channel impulse response h[n] = sum_k g_k sinc(n - tau_k fs),
    each sinc truncated to +/- span samples (Kaiser window), as in the OFDM primer.
    Samples before n = 0 are dropped, so h[0] corresponds to delay 0."""
    d = np.asarray(delays_ns) * 1e-9 * fs
    h = np.zeros(int(np.ceil(d.max())) + span + 1, dtype=np.complex128)
    m = np.arange(-span, span + 1)
    w = np.kaiser(m.size, beta)
    for dk, gk in zip(d, gains):
        idx = int(np.round(dk)) + m
        ok = idx >= 0
        h[idx[ok]] += gk * np.sinc(idx[ok] - dk) * w[ok]
    return h


def tdl_a_channel(ds_ns: float = 100.0, fs: float = FS, rng=None) -> np.ndarray:
    """Shortcut: one sampled TDL-A impulse response."""
    return sampled_cir(*tdl_a_realization(ds_ns, rng), fs=fs)


def awgn(n: int, noise_var: float, rng=None) -> np.ndarray:
    """n samples of circularly-symmetric complex Gaussian noise of variance noise_var."""
    rng = np.random.default_rng(rng)
    return np.sqrt(noise_var / 2) * (rng.standard_normal(n) + 1j * rng.standard_normal(n))


def delay(x: np.ndarray, d: int, length: int) -> np.ndarray:
    """x delayed by d samples (d >= 0), zero-padded or truncated to `length` samples."""
    y = np.zeros(length, dtype=np.complex128)
    n = max(0, min(len(x), length - d))
    y[d:d + n] = x[:n]
    return y
