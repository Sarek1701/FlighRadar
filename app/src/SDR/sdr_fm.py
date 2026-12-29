from sdr_adsb import *
import numpy as np
from ADSB.ADSB_struct import *

def process_adsb(samples: np.ndarray) -> list[ADSB_frame]:
    """Pipeline ADS-B — retourne les trames valides en objets ADSB_frame."""
    mag        = np.abs(samples)
    mean      = np.mean(mag)
    max_val   = np.max(mag)


    threshold  = np.percentile(mag, 60)
    candidates = detect_preamble(mag, threshold)
    frames     = []

    for pos in candidates:
        bits  = demodulate_ppm(mag, pos)
        frame = bits_to_bytes(bits)
        if frame is None:
            continue
        try:
            adsb_frame = ADSB_frame(frame)
            frames.append(adsb_frame)
        except ValueError:
            continue

    return frames


def main():
    sdr = RTL_SDR()
    #sdr.run_built_in_test()

    #if not sdr.built_in_test.RECEIVER_OK:
    #    print("Récepteur KO — arrêt.")
    #    sdr.close()
    #    return

    sdr.configure(freq=FREQ_ADSB, sample_rate=SAMPLE_RATE)
    sdr.find_optimal_gain(target_db=-30.0)

    print(f"\nÉcoute ADS-B sur {FREQ_ADSB/1e6:.1f} MHz")
    print("Ctrl+C pour arrêter\n")
    print(f"  {'#':>6}  {'Trame'}")
    print(f"  {'-'*6}  {'-'*60}")

    count = 0
    try:
        while True:
            samples = sdr.read_samples()
            frames  = process_adsb(samples)

            for frame in frames:
                count += 1
                print(f"  {count:>6}  {frame}")

    except KeyboardInterrupt:
        print(f"\nArrêt — {count} trames reçues.")
    finally:
        sdr.close()


if __name__ == "__main__":
    main()