import ctypes
from dataclasses import dataclass
import os
from typing import Any, Callable
import numpy as np
import logging

log = logging.getLogger(__name__)

# --- Constantes ADS-B / Mode S ---
SAMPLE_RATE     = 2_000_000
FREQ_ADSB       = 1_090_000_000
PREAMBLE_LEN    = 16
BIT_LEN         = 2
PAYLOAD_BITS_SHORT    = 56
PAYLOAD_BITS_LONG = 112
PAYLOAD_SAMPLES_SHORT = PAYLOAD_BITS_SHORT * BIT_LEN
PAYLOAD_SAMPLES_LONG = PAYLOAD_BITS_LONG * BIT_LEN
READ_SIZE       = 512 * 1024


# =============================================================================
# SDR — Interface ctypes avec librtlsdr
# =============================================================================
@dataclass
class SDR_BIT():
    BIT_RUN: bool = False
    ANTENNA_OK: bool = False
    RECEIVER_OK: bool = False



def _suppress_output(func: Callable[..., Any], *args: Any) -> Any:
    """Supprime stdout et stderr au niveau des file descriptors C."""
    devnull = os.open(os.devnull, os.O_WRONLY)
    old_stdout = os.dup(1)
    old_stderr = os.dup(2)
    os.dup2(devnull, 1)
    os.dup2(devnull, 2)
    try:
        return func(*args)
    finally:
        os.dup2(old_stdout, 1)
        os.dup2(old_stderr, 2)
        os.close(devnull)
        os.close(old_stdout)
        os.close(old_stderr)

class RTL_SDR:
    def __init__(self, device_index: int = 0):
        self.lib: ctypes.CDLL = ctypes.CDLL("librtlsdr.so")
        self._configure_api()
        self.dev: ctypes.c_void_p = self._open(device_index)
        self.built_in_test: SDR_BIT = SDR_BIT()

    def _configure_api(self):
        """Déclare les types des fonctions librtlsdr."""
        lib = self.lib
        lib.rtlsdr_open.argtypes            = [ctypes.POINTER(ctypes.c_void_p), ctypes.c_uint]
        lib.rtlsdr_close.argtypes           = [ctypes.c_void_p]
        lib.rtlsdr_set_sample_rate.argtypes = [ctypes.c_void_p, ctypes.c_uint]
        lib.rtlsdr_set_center_freq.argtypes = [ctypes.c_void_p, ctypes.c_uint]
        lib.rtlsdr_get_center_freq.argtypes = [ctypes.c_void_p]
        lib.rtlsdr_get_center_freq.restype  = ctypes.c_uint
        lib.rtlsdr_set_tuner_gain_mode.argtypes = [ctypes.c_void_p, ctypes.c_int]
        lib.rtlsdr_reset_buffer.argtypes    = [ctypes.c_void_p]
        lib.rtlsdr_set_freq_correction.argtypes = [ctypes.c_void_p, ctypes.c_int]
        lib.rtlsdr_set_direct_sampling.argtypes = [ctypes.c_void_p, ctypes.c_int]
        lib.rtlsdr_read_sync.argtypes       = [
            ctypes.c_void_p,
            ctypes.c_void_p,
            ctypes.c_int,
            ctypes.POINTER(ctypes.c_int)
        ]

    def _open(self, index: int) -> ctypes.c_void_p:
        dev_p = ctypes.c_void_p()
        if _suppress_output(self.lib.rtlsdr_open, ctypes.byref(dev_p), index) != 0:
            raise RuntimeError(f"Cannot open device RTL-SDR #{index}")
        return dev_p
    
    @property
    def center_freq(self) -> int:
        return self.lib.rtlsdr_get_center_freq(self.dev)

    def configure(self, freq: int|None = None, sample_rate: int = SAMPLE_RATE, gain: int|None = None, ppm_correction:int = 26, direct_sampling:bool =False):
        if freq is None:
            if self.center_freq == 0:
                raise ValueError("Frequency shall not be None for first configuration.")
            else:
                frequency = self.center_freq
        else:
            frequency = freq

        lib, dev = self.lib, self.dev
        _suppress_output(lib.rtlsdr_set_direct_sampling, dev, direct_sampling)  # 0 = désactivé (normal)
        _suppress_output(lib.rtlsdr_set_sample_rate, dev, sample_rate)
        _suppress_output(lib.rtlsdr_set_freq_correction, dev, ppm_correction)  # ajuste si nécessaire
        _suppress_output(lib.rtlsdr_set_center_freq, dev, frequency)
        if gain is not None:
            if gain not in self.get_gains():
                raise ValueError(f"Gain {gain} not supported. Available gains : {self.get_gains()}")
            _suppress_output(lib.rtlsdr_set_tuner_gain_mode, dev, 1)  # 1 = gain manuel
            _suppress_output(lib.rtlsdr_set_tuner_gain, dev, gain)
        else:
            _suppress_output(lib.rtlsdr_set_tuner_gain_mode, dev, 0)  # 0 = gain auto
        _suppress_output(lib.rtlsdr_reset_buffer, dev)


    def read_samples(self, n: int = READ_SIZE) -> np.ndarray:
        buf   = (ctypes.c_uint8 * n)()
        n_read = ctypes.c_int()
        self.lib.rtlsdr_read_sync( self.dev, buf, n, ctypes.byref(n_read))
        #_suppress_output(self.lib.rtlsdr_read_sync, self.dev, buf, n, ctypes.byref(n_read))

        raw     = np.frombuffer(buf, dtype=np.uint8)[:n_read.value]
        iq      = (raw.astype(np.float32) - 127.5) / 127.5
        return iq[0::2] + 1j * iq[1::2]
    
    def get_gains(self) -> list[int]:
        n = _suppress_output(self.lib.rtlsdr_get_tuner_gains, self.dev, None)
        gains = (ctypes.c_int * n)()
        _suppress_output(self.lib.rtlsdr_get_tuner_gains, self.dev, gains)
        return list(gains)
    
    def find_optimal_gain(self, target_db: float = -20.0) -> None:
        gains = [g for g in self.get_gains() if g > 0]
        best_gain = gains[0]

        for gain in gains:
            self.configure(gain=gain)
            samples = self.read_samples(16 * 1024)
            mag     = np.abs(samples)

            power   = 10 * np.log10(np.mean(mag**2) + 1e-12)

            if power < target_db:
                best_gain = gain
            else:
                break
        self.configure(gain=best_gain)

    def close(self):
        _suppress_output(self.lib.rtlsdr_close, self.dev)

    def run_built_in_test(self) -> None:
        log.info("Running built-in test on FM band...")

        original_freq = self.center_freq

        def scan_fm_band(sdr: RTL_SDR, start:int=87_500_000, stop:int=108_000_000, step:int=100_000):
            """Scanne la bande FM et retourne les fréquences avec le plus de signal."""
            log.info(f"Scan FM {start/1e6:.1f} – {stop/1e6:.1f} MHz...")
            results:list[tuple[int, float]] = []

            for freq in range(start, stop, step):
                sdr.configure(freq=freq, sample_rate=SAMPLE_RATE, gain=9)
                samples = sdr.read_samples(16 * 1024)  # petite lecture pour le scan
                power   = 10 * np.log10(np.mean(np.abs(samples)**2) + 1e-12)
                results.append((freq, power))

            # Trie par puissance décroissante
            results.sort(key=lambda x: x[1], reverse=True)
            return results

        self.configure(freq=100_000_000)
        self.find_optimal_gain(target_db=-20.0)
        results = scan_fm_band(self)

        best_freq, _ = results[0]       

        self.configure(freq=best_freq)
        samples = self.read_samples()

        power = 10 * np.log10(np.mean(np.abs(samples)**2) + 1e-12)

        if power > -30:
            self.built_in_test.BIT_RUN = True
            self.built_in_test.ANTENNA_OK = True
            self.built_in_test.RECEIVER_OK = True

        elif power > -50:
            self.built_in_test.BIT_RUN = True
            self.built_in_test.ANTENNA_OK = False
            self.built_in_test.RECEIVER_OK = True
        else:
            self.built_in_test.BIT_RUN = True
            self.built_in_test.ANTENNA_OK = False
            self.built_in_test.RECEIVER_OK = False
        if original_freq != 0:
            self.configure(freq=original_freq, sample_rate=SAMPLE_RATE)
            self.find_optimal_gain()
        


# =============================================================================
# Signal — Traitement du signal
# =============================================================================

def compute_magnitude(samples: np.ndarray) -> np.ndarray:
    """Amplitude du signal IQ."""
    return np.abs(samples)


def detect_preamble(mag: np.ndarray, threshold: float, n_bits: int = PAYLOAD_BITS_LONG) -> list[int]:
    n = len(mag) - PREAMBLE_LEN - n_bits

    pulse_mean = (mag[0:n]    + mag[1:n+1]  +
                  mag[4:n+4]  + mag[5:n+5]  +
                  mag[14:n+14] + mag[15:n+15] +
                  mag[18:n+18] + mag[19:n+19]) / 8

    gap_mean   = (mag[2:n+2]  + mag[3:n+3]  +
                  mag[6:n+6]  +
                  mag[10:n+10] + mag[11:n+11]) / 5

    mask = (pulse_mean > gap_mean * 3.0) & (pulse_mean > threshold) & (gap_mean < threshold)

    return list(np.where(mask)[0])

def demodulate_ppm(mag: np.ndarray, start: int, inverted: bool=False, offest_adj:int = 0, n_bits:int = PAYLOAD_BITS_LONG) -> list[int]:
    """
    Démodulation PPM — chaque bit = 2 échantillons :
      [H, L] → 1
      [L, H] → 0
      [égal] → -1 (indéterminé)
    """
    bits:   list[int] = []
    offset = start + PREAMBLE_LEN + offest_adj # 16 échantillons

    for i in range(n_bits):
        s    = offset + i * BIT_LEN  # pas de 2
        a, b = mag[s], mag[s + 1]
        if inverted:
            a,b = b,a
        #if i < 16:  # debug premiers bits
        #   print(f"    bit {i:3d}: a={a:.4f} b={b:.4f} diff={abs(a-b):.4f} → ", end="")
        if   a > b: bits.append(1)
        elif b > a: bits.append(0)
        else:       bits.append(-1)

    return bits


def bits_to_bytes(bits: list[int], max_undefined: int = 3) -> bytes | None:
    """
    Convertit les bits en bytes.
    Rejette si plus de max_undefined bits indéterminés.
    """
    if bits[:56].count(-1) <= max_undefined and bits[56:].count(-1) > 20:
        bits = bits[:56]
    elif bits.count(-1) > max_undefined:
        return None

    # Corrige les rares -1 restants par le bit précédent
    corrected = bits.copy()
    for i in range(len(corrected)):
        if corrected[i] == -1:
            corrected[i] = corrected[i-1] if i > 0 else 0

    result = []
    for i in range(0, len(corrected), 8):
        byte = 0
        for b in corrected[i:i+8]:
            byte = (byte << 1) | b
        result.append(byte)
    return bytes(result)

