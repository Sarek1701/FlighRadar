
from SDR.sdr_adsb import *
import numpy as np
from ADSB.ADSB_struct import *

ADSB_GAIN = 364

def score_preamble(mag, pos):
    """Retourne le score de corrélation du préambule [0..1]"""
    hi = [0,1,4,5,14,15]
    lo = [2,3,6,7,8,9,10,11]
    h = np.mean([mag[pos+i] for i in hi])
    l = np.mean([mag[pos+i] for i in lo])
    return h / (l + 1e-9)

def process_adsb(samples: np.ndarray, debug: bool = False) -> list[ADSB_frame]:
    mag   = np.abs(samples)
    mean  = float(np.mean(mag))
    p95 = np.percentile(mag, 95)
    p99 = np.percentile(mag, 99)
    ratio = p99 / mean
    # Ignore les buffers sans signal fort
    if ratio < 3.0:
        return []
    frames = []
    for n_bits, n_bytes in [(PAYLOAD_BITS_LONG, 14), (PAYLOAD_BITS_SHORT, 7)]:

        # Seuil adaptatif basé sur la moyenne locale
        threshold  = mean*1.5
        candidates = detect_preamble(mag, threshold, n_bits)

        # Quand ratio > 10, affiche les 30 échantillons autour du pic
        if ratio > 10:
            peak = np.argmax(mag)
            start = max(0, peak - 5)
            end   = min(len(mag), start + 30)
            print(f"\n  Pic à i={peak}  ratio={ratio:.1f}x")
            for j in range(start, end):
                bar = '█' * int(mag[j] / threshold * 30)
                hi  = 'H' if mag[j] > threshold else 'l'
                print(f"    [{j-start:2d}] {hi} {mag[j]:.4f}  {bar}")

        

        if debug:
            print(f"  ratio={ratio:.1f}x  threshold={threshold:.4f}  candidats={len(candidates)}")

        scores = [(pos,score_preamble(mag, pos)) for pos in candidates]
        median_score = np.median([s for  _,s in scores])
        candidates = [pos for pos, s in scores if s > max(1.5, median_score * 1.2)]
        for pos in candidates:
            # Vérifie que les pulses du préambule ont une énergie suffisante
            pulse_positions = [pos, pos+1, pos+4, pos+5, pos+14, pos+15, pos+18, pos+19]
            pulse_mean = np.mean([mag[p] for p in pulse_positions])

            if pulse_mean < p95:  # les pulses doivent être dans le top 5%
                #if debug:
                    #print(f"  Candidat i={pos} rejeté — pulse_mean={pulse_mean:.4f} < p95={p95:.4f}")
                continue

            #if debug:
                #print(f"  Candidat i={pos} accepté — pulse_mean={pulse_mean:.4f}")      



            for pos_offset in [-1, 0, 1, 2]:
                actual_pos = pos + pos_offset
                bits  = demodulate_ppm(mag, actual_pos, False, offest_adj=0, n_bits=n_bits)
                undefined = bits.count(-1)

                if undefined <= 6:
                    print(f"************************************")
                    print(f"length: {n_bits}")
                    print(f"pos offset: {pos_offset}")
                    print(f"\n  === Candidat i={actual_pos} ({undefined} indéterminés) ===")
                    offset = actual_pos + PREAMBLE_LEN
                    for j in range(20):  # 20 premiers bits
                        s = offset + j * BIT_LEN
                        a, b = mag[s], mag[s+1]
                        #print(f"    bit {j:3d}: [{s}]={a:.4f} [{s+1}]={b:.4f} diff={abs(a-b):.4f} → {bits[j]}")

                    bits_shifted = bits[:n_bits]  # ou 112
                    frame = bits_to_bytes(bits_shifted, max_undefined=6)

                    if frame is None:
                        print(f"  Rejeté i={actual_pos} — {undefined} bits indéterminés")
                        continue
                    try:
                        adsb_frame = ADSB_frame(frame[:n_bytes])
                        received = adsb_frame.received_crc
                        computed = adsb_frame._compute_crc()
                        
                        df = (frame[0] >> 3) & 0x1F
                        print(f"  raw: {frame.hex().upper()}  DF={df} received={received:06X}, computed={computed:06X},   {'OK' if adsb_frame.valid else 'KO'}")
                    except ValueError, NotImplementedError:
                        continue
                    if adsb_frame.valid:
                        frames.append(adsb_frame)

    return frames


def main():
    sdr = RTL_SDR()
    """sdr.run_built_in_test()

    if not sdr.built_in_test.RECEIVER_OK:
        print("Récepteur KO — arrêt.")
        sdr.close()
        return"""

    sdr.configure(freq=FREQ_ADSB, sample_rate=SAMPLE_RATE, gain=ADSB_GAIN)
    print(f"\nÉcoute ADS-B sur {FREQ_ADSB/1e6:.1f} MHz  gain={ADSB_GAIN/10:.1f} dB")
    print("Ctrl+C pour arrêter\n")

    count = 0
    try:
        while True:
            samples = sdr.read_samples()
            frames  = process_adsb(samples, debug=True)

            for frame in frames:
                count += 1
                print(f"  [{count:>4}] {frame}")

    except KeyboardInterrupt:
        print(f"\nArrêt — {count} trames reçues.")
    finally:
        sdr.close()


if __name__ == "__main__":
    main()