import random

# ============================================================
# ADS-B / Mode S Random Frame Generator
# ============================================================
#
# Génère des trames ADS-B DF17 réalistes.
#
# - DF17
# - ICAO aléatoire
# - Type Code configurable
# - CRC Mode-S correct
#
# Sortie :
#   trame ADS-B sous forme d'octets (14 bytes)
#
# ============================================================

MODES_POLY: int = 0xFFF409


# ------------------------------------------------------------
# CRC Mode S
# ------------------------------------------------------------

def modes_crc(msg_bytes: bytes | bytearray | memoryview) -> int:
    """
    Compute Mode S CRC (24 bits)
    msg_bytes: bytes-like object (11 bytes for ADS-B payload)
    """

    crc = 0

    for b in msg_bytes:
        crc ^= (b << 16)

        for _ in range(8):
            if crc & 0x800000:
                crc = ((crc << 1) ^ MODES_POLY) & 0xFFFFFF
            else:
                crc = (crc << 1) & 0xFFFFFF

    return crc


# ------------------------------------------------------------
# Helpers
# ------------------------------------------------------------

def set_bits(buffer: bytearray, start_bit: int, bit_count: int, value: int) -> None:
    """
    Write value into bitfield
    """

    for i in range(bit_count):
        bit = (value >> (bit_count - 1 - i)) & 1

        pos = start_bit + i
        byte_index = pos // 8
        bit_index = 7 - (pos % 8)

        if bit:
            buffer[byte_index] |= (1 << bit_index)
        else:
            buffer[byte_index] &= ~(1 << bit_index)


# ------------------------------------------------------------
# Callsign encoding
# ------------------------------------------------------------

CHARSET = "#ABCDEFGHIJKLMNOPQRSTUVWXYZ#####_###############0123456789######"

def encode_callsign(cs: str) -> int:
    cs = cs.ljust(8)[:8]

    bits = 0

    for c in cs:
        idx = CHARSET.find(c)
        if idx < 0:
            idx = 0

        bits = (bits << 6) | idx

    return bits


# ------------------------------------------------------------
# ADS-B generators
# ------------------------------------------------------------

def generate_callsign_frame() -> bytes:
    """
    Type Code 1-4
    Aircraft identification
    """

    msg = bytearray(14)

    # DF17
    set_bits(msg, 0, 5, 17)

    # CA
    set_bits(msg, 5, 3, 5)

    # ICAO
    icao = random.randint(0, 0xFFFFFF)
    set_bits(msg, 8, 24, icao)

    # Type code
    tc = random.randint(1, 4)
    set_bits(msg, 32, 5, tc)

    # Emitter category
    set_bits(msg, 37, 3, random.randint(0, 7))

    # Random callsign
    airline = random.choice([
        "AFR", "BAW", "DLH", "UAE", "KLM",
        "AAL", "UAL", "RYR", "EZY", "IBE"
    ])

    number = random.randint(1, 9999)

    callsign = f"{airline}{number}"

    encoded = encode_callsign(callsign)
    set_bits(msg, 40, 48, encoded)

    # CRC
    crc = modes_crc(msg[:11])

    msg[11] = (crc >> 16) & 0xFF
    msg[12] = (crc >> 8) & 0xFF
    msg[13] = crc & 0xFF

    return bytes(msg)


def generate_airborne_position() -> bytes:
    """
    Type Code 9-18
    Airborne position
    """

    msg = bytearray(14)

    set_bits(msg, 0, 5, 17)
    set_bits(msg, 5, 3, 5)

    icao = random.randint(0, 0xFFFFFF)
    set_bits(msg, 8, 24, icao)

    tc = random.randint(9, 18)
    set_bits(msg, 32, 5, tc)

    # Surveillance status
    set_bits(msg, 37, 2, 0)

    # NIC supplement
    set_bits(msg, 39, 1, 0)

    # Altitude
    altitude = random.randint(1000, 40000)
    alt_code = altitude // 25

    set_bits(msg, 40, 12, alt_code)

    # CPR format
    cpr_flag = random.randint(0, 1)
    set_bits(msg, 53, 1, cpr_flag)

    # CPR lat/lon
    cpr_lat = random.randint(0, 131071)
    cpr_lon = random.randint(0, 131071)

    set_bits(msg, 54, 17, cpr_lat)
    set_bits(msg, 71, 17, cpr_lon)

    crc = modes_crc(msg[:11])

    msg[11] = (crc >> 16) & 0xFF
    msg[12] = (crc >> 8) & 0xFF
    msg[13] = crc & 0xFF

    return bytes(msg)


def generate_velocity() -> bytes:
    """
    Type Code 19
    Airborne velocity
    """

    msg = bytearray(14)

    set_bits(msg, 0, 5, 17)
    set_bits(msg, 5, 3, 5)

    icao = random.randint(0, 0xFFFFFF)
    set_bits(msg, 8, 24, icao)

    # Type code
    set_bits(msg, 32, 5, 19)

    # Subtype
    set_bits(msg, 37, 3, 1)

    ew_velocity = random.randint(0, 600)
    ns_velocity = random.randint(0, 600)

    set_bits(msg, 46, 10, ew_velocity)
    set_bits(msg, 57, 10, ns_velocity)

    vertical_rate = random.randint(0, 3000)
    set_bits(msg, 68, 9, vertical_rate)

    crc = modes_crc(msg[:11])

    msg[11] = (crc >> 16) & 0xFF
    msg[12] = (crc >> 8) & 0xFF
    msg[13] = crc & 0xFF

    return bytes(msg)


# ------------------------------------------------------------
# Main random selector
# ------------------------------------------------------------

def generate_adsb_frame() -> bytes:

    choice = random.choice([
        "callsign",
        "position",
        "velocity"
    ])

    if choice == "callsign":
        return generate_callsign_frame()

    elif choice == "position":
        return generate_airborne_position()

    else:
        return generate_velocity()


# ------------------------------------------------------------
# Demo
# ------------------------------------------------------------

if __name__ == "__main__":

    for _ in range(10):
        print(generate_adsb_frame().hex().upper())