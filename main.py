
from ADSB_random import generate_adsb_frame
from enum import Enum
from math import floor, cos, pi, acos


# LFRB = (48.4477, -4.4184) #Position de référence pour le calcul de la position à partir du format CPR à Brest
# Position de référence pour le calcul de la position à partir du format CPR à Paris
LFRB = (52.258, 3.918)


class ADSB_Capability(Enum):
    LEVEL1 = 0
    RESERVED1 = 1
    RESERVED2 = 2
    RESERVED3 = 3
    LEVEL2_GROUND = 4
    LEVEL2_AIRBORNE = 5
    LEVEL2_AIR_GND = 6
    DOWNLINK0 = 7


class ADSB_typeCode(Enum):
    AIRCRAFT_IDENTIFICATION1 = 1
    AIRCRAFT_IDENTIFICATION2 = 2
    AIRCRAFT_IDENTIFICATION3 = 3
    AIRCRAFT_IDENTIFICATION4 = 4
    SURFACE_POSITION1 = 5
    SURFACE_POSITION2 = 6
    SURFACE_POSITION3 = 7
    SURFACE_POSITION4 = 8
    AIRBORNE_POSITION_BARO_1 = 9
    AIRBORNE_POSITION_BARO_2 = 10
    AIRBORNE_POSITION_BARO_3 = 11
    AIRBORNE_POSITION_BARO_4 = 12
    AIRBORNE_POSITION_BARO_5 = 13
    AIRBORNE_POSITION_BARO_6 = 14
    AIRBORNE_POSITION_BARO_7 = 15
    AIRBORNE_POSITION_BARO_8 = 16
    AIRBORNE_POSITION_BARO_9 = 17
    AIRBORNE_POSITION_BARO_10 = 18
    AIRBORNE_VELOCITY = 19
    AIRBORNE_POSITION_GNSS_1 = 20
    AIRBORNE_POSITION_GNSS_2 = 21
    AIRBORNE_POSITION_GNSS_3 = 22
    RESERVED1 = 23
    RESERVED2 = 24
    RESERVED3 = 25
    RESERVED4 = 26
    RESERVED5 = 27
    AIRCRAFT_STATUS = 28
    TARGET_STATE_AND_STATUS = 29
    RESERVED6 = 30
    AIRCRAFT_OPERATION_STATUS = 31


class ADSB_typeCodeReduced(Enum):
    RESERVED = 0
    AIRCRAFT_IDENTIFICATION = 1
    SURFACE_POSITION = 2
    AIRBORNE_POSITION = 3
    AIRBORNE_VELOCITY = 4
    AIRCRAFT_STATUS = 5
    TARGET_STATE_AND_STATUS = 6


class ADSB_CPRFormat(Enum):
    EVEN = 0
    ODD = 1


class ADSB_AltitudeReference(Enum):
    BAROMETRIC = 0
    GNSS = 1


class ADSB_PositionSurveillanceStatus(Enum):
    NO_CONDITION = 0
    PERMANENT_ALERT = 1
    TEMPORARY_ALERT = 2
    SPI_CONDITION = 3


class ADSB_CATEGORY(Enum):
    RESERVED1 = 0
    NO_INFORMATION = 1
    EMERGENCY_VEHICLE = 21
    SERVICE_VEHICLE = 22
    GROUND_OBSTRUCTION = 23
    RESERVED2 = 24
    RESERVED3 = 25
    RESERVED4 = 26
    RESERVED5 = 27
    GLIDER = 31
    LIGHTER_THAN_AIR = 32
    PARACHUTIST = 33
    ULTRA_LIGHT = 34
    RESERVED6 = 35
    UNMANNED_AERIAL_VEHICLE = 36
    SPACE_VEHICLE = 37
    LIGHT = 41
    MEDIUM1 = 42
    MEDIUM2 = 43
    HIGH_VORTEX_LARGE = 44
    HEAVY = 45
    HIGHLY_MANUV = 46
    ROTORCRAFT = 47


class ADSB_GroundSpeedType(Enum):
    NOT_AVAILABLE = 0
    STOPPED = 1
    RESERVED = 2
    VALID = 3


class ADSB_AIRCRAFT_IDENTIFICATION:
    def __init__(self, message: bytes):
        self.message = message
        self.__type_code = ADSB_typeCode((message[0] >> 3) & 0x1F)
        self.__CA = message[0] & 0x07
        if self.__type_code == ADSB_typeCode.AIRCRAFT_IDENTIFICATION1:
            self.category = ADSB_CATEGORY(0)
        elif self.__CA == 0:
            self.category = ADSB_CATEGORY(1)
        else:
            try:
                self.category = ADSB_CATEGORY(
                    self.__type_code.value*10 + self.__CA)
            except ValueError:
                self.category = ADSB_CATEGORY(1)

        character_bytes = int.from_bytes(message[1:], byteorder='big')
        total_bits = 48

        # Extraction des groupes de 6 bits
        groups: list[int] = []

        for shift in range(total_bits - 6, -1, -6):
            groups.append((character_bytes >> shift) & 0x3F)

        character_mapping = "#ABCDEFGHIJKLMNOPQRSTUVWXYZ##### ###############0123456789######"
        self.callsign = "".join(
            character_mapping[c] for c in groups).replace("#", " ").strip()

    def __str__(self):
        return f"Category: {self.category.name}, Callsign: {self.callsign}"

    def __repr__(self) -> str:
        return self.__str__()


class ADSB_POSITION:
    def __init__(self, message: bytes):
        self.message = message
        self._type_code = ADSB_typeCode((message[0] >> 3) & 0x1F)
        self.time = message[2] >> 3 & 0x01 == 1  # 1 bit du troisième octet
        self.cpr_format = ADSB_CPRFormat(
            message[2] >> 2 & 0x01)  # 1 bit du troisième octet
        # 2 octets du troisième octet, 8 octets du quatrième octet et 7 octets du cinquième octet
        self.cpr_latitude = ((message[2] & 0x3) << 15 | (
            message[3] & 0xFF) << 7 | (message[4] & 0xFE) >> 1)
        # 1 octet du cinquième octet, 8 octets du sixième octet et 8 octets du septième octet
        self.cpr_longitude = ((message[4] & 0x01) << 16 | (
            message[5] & 0xFF) << 8 | (message[6] & 0xFF))

    def compute_position(self, reference_position: tuple[float, float], surface: bool = False) -> None:
        Nz = 15
        if surface:
            area_width = 90
        else:
            area_width = 360
        # Latitude
        dLat = area_width / (4 * Nz - self.cpr_format.value)
        j = floor(reference_position[0] / dLat) + floor(
            0.5 + (reference_position[0] % dLat) / dLat - self.cpr_latitude / (2**17))
        self.latitude = dLat * (j + self.cpr_latitude / (2**17))

        # Longitude
        def NL(lat: float) -> int:
            if lat == 0:
                return 59
            elif lat == 87 or lat == -87:
                return 2
            elif lat > 87 or lat < -87:
                return 1
            else:
                a = 1 - cos(pi / (2 * Nz))
                b = cos(pi * lat / 180)
                c = a / (b**2)
                return floor(2 * pi / acos(1 - c))

        dlon = area_width / max(NL(self.latitude) - self.cpr_format.value, 1)
        m = floor(reference_position[1] / dlon) + floor(
            0.5 + (reference_position[1] % dlon) / dlon - self.cpr_longitude / (2**17))
        self.longitude = dlon * (m + self.cpr_longitude / (2**17))


class ADSB_AIRBORNE_POSITION(ADSB_POSITION):
    def __init__(self, message: bytes):
        super().__init__(message)
        if self._type_code.value >= ADSB_typeCode.AIRBORNE_POSITION_BARO_1.value and self._type_code.value <= ADSB_typeCode.AIRBORNE_POSITION_BARO_10.value:
            self.altitude_reference = ADSB_AltitudeReference.BAROMETRIC
        elif self._type_code.value >= ADSB_typeCode.AIRBORNE_POSITION_GNSS_1.value and self._type_code.value <= ADSB_typeCode.AIRBORNE_POSITION_GNSS_3.value:
            self.altitude_reference = ADSB_AltitudeReference.GNSS
        else:
            raise ValueError("Invalid type code for AIRBORNE_POSITION")
        self.surveillance_status = ADSB_PositionSurveillanceStatus(
            (message[0] >> 1) & 0x03)  # 2 bits dans le premier octet
        # 1 bit dans le premier octet
        self.single_antenna = (message[0] & 0x01) == 1
        # 12 bits à partir du deuxième octet et 4 bits du troisième octet
        self.raw_altitude = message[1] << 8 | message[2] >> 4
        self.compute_position(LFRB)
        self.compute_altitude()

    def compute_altitude(self) -> None:
        if self.altitude_reference == ADSB_AltitudeReference.BAROMETRIC:
            q = self.raw_altitude & 0x10 != 0
            altitude_bits = self.raw_altitude & 0x0F | (
                self.raw_altitude & 0x7F0) >> 1
            if q:
                self.altitude = altitude_bits * 25 - 1000
            else:
                self.altitude = altitude_bits * 100 - 1000
        elif self.altitude_reference == ADSB_AltitudeReference.GNSS:
            self.altitude = self.raw_altitude * 3.280839895
        else:
            raise ValueError("Invalid altitude reference")

    def __str__(self):
        return f"Altitude Reference: {self.altitude_reference.name}, Surveillance Status: {self.surveillance_status.name}, Single Antenna: {self.single_antenna}, Altitude: {self.altitude}, Time: {self.time}, CPR Format: {self.cpr_format.name}, CPR Latitude: {self.cpr_latitude}, CPR Longitude: {self.cpr_longitude}, Computed Latitude: {self.latitude}, Computed Longitude: {self.longitude}"

    def __repr__(self) -> str:
        return self.__str__()


class ADSB_SURFACE_POSITION(ADSB_POSITION):
    def __init__(self, message: bytes):
        super().__init__(message)
        self.compute_position(LFRB, surface=True)
        # 3 bits dans le premier octet, 4 dans le deuxième octet
        movement = (message[0] & 0x07) << 3 | (message[1] & 0xF0) >> 4
        # 1 bit dans le deuxième octet
        self.ground_track_valid = (message[1] & 0x08) != 0
        # 3 bits dans le deuxième octet, 4 dans le troisième octet
        ground_track = (message[1] & 0x07) << 3 | (message[2] & 0xF0) >> 4
        self.ground_track = ground_track * 360 / 128

        if movement == 0:
            self.ground_speed_type = ADSB_GroundSpeedType.NOT_AVAILABLE
            self.ground_speed = 0
        elif movement == 1:
            self.ground_speed_type = ADSB_GroundSpeedType.STOPPED
            self.ground_speed = 0
        elif movement >= 2 and movement <= 8:
            self.ground_speed_type = ADSB_GroundSpeedType.VALID
            self.ground_speed = movement * 0.125
        elif movement >= 9 and movement <= 12:
            self.ground_speed_type = ADSB_GroundSpeedType.VALID
            self.ground_speed = movement * 0.25
        elif movement >= 13 and movement <= 38:
            self.ground_speed_type = ADSB_GroundSpeedType.VALID
            self.ground_speed = movement * 0.5
        elif movement >= 39 and movement <= 93:
            self.ground_speed_type = ADSB_GroundSpeedType.VALID
            self.ground_speed = movement * 1
        elif movement >= 94 and movement <= 108:
            self.ground_speed_type = ADSB_GroundSpeedType.VALID
            self.ground_speed = movement * 2
        elif movement >= 109 and movement <= 124:
            self.ground_speed_type = ADSB_GroundSpeedType.VALID
            self.ground_speed = movement * 5
        else:
            self.ground_speed_type = ADSB_GroundSpeedType.RESERVED
            self.ground_speed = 0

    def __str__(self):
        return f"Ground Speed Type: {self.ground_speed_type.name}, Ground Speed: {self.ground_speed} knots, Ground Track Valid: {self.ground_track_valid}, Ground Track: {self.ground_track} degrees, Time: {self.time}, CPR Format: {self.cpr_format.name}, CPR Latitude: {self.cpr_latitude}, CPR Longitude: {self.cpr_longitude}, Computed Latitude: {self.latitude}, Computed Longitude: {self.longitude}"

    def __repr__(self) -> str:
        return self.__str__()


class ADSB_message():
    def __init__(self, message: bytes) -> None:
        self.message = message
        self.type_code = ADSB_typeCode((message[0] >> 3) & 0x1F)
        if self.type_code in [ADSB_typeCode.AIRCRAFT_IDENTIFICATION1, ADSB_typeCode.AIRCRAFT_IDENTIFICATION2, ADSB_typeCode.AIRCRAFT_IDENTIFICATION3, ADSB_typeCode.AIRCRAFT_IDENTIFICATION4]:
            self.data = ADSB_AIRCRAFT_IDENTIFICATION(message)
            self.type_code_reduced = ADSB_typeCodeReduced.AIRCRAFT_IDENTIFICATION
        elif self.type_code.value >= ADSB_typeCode.AIRBORNE_POSITION_BARO_1.value and self.type_code.value <= ADSB_typeCode.AIRBORNE_POSITION_BARO_10.value or self.type_code.value >= ADSB_typeCode.AIRBORNE_POSITION_GNSS_1.value and self.type_code.value <= ADSB_typeCode.AIRBORNE_POSITION_GNSS_3.value:
            self.data = ADSB_AIRBORNE_POSITION(message)
            self.type_code_reduced = ADSB_typeCodeReduced.AIRBORNE_POSITION
        elif self.type_code.value >= ADSB_typeCode.SURFACE_POSITION1.value and self.type_code.value <= ADSB_typeCode.SURFACE_POSITION4.value:
            self.data = ADSB_SURFACE_POSITION(message)
            self.type_code_reduced = ADSB_typeCodeReduced.SURFACE_POSITION
        else:
            self.data = message[1:]
            self.type_code_reduced = ADSB_typeCodeReduced.RESERVED

    def __str__(self) -> str:
        return f"Type Code: {self.type_code.name}, Data: {self.data}"

    def __repr__(self) -> str:
        return self.__str__()


class ADSB_frame:
    def __init__(self, frame: bytes):
        self.frame = frame
        if len(frame) != 14:
            raise ValueError("Frame must be 14 bytes long")
        self.DF = (frame[0] >> 3) & 0x1F
        self.CA = ADSB_Capability(frame[0] & 0x07)
        self.ICAO = (frame[1] << 16) | (frame[2] << 8) | frame[3]
        self.raw_message = frame[4:11]
        crc = (self.frame[11] << 16) |        (self.frame[12] << 8)  |        self.frame[13]
        self.message = ADSB_message(self.raw_message)
        self.valid = crc == self.compute_crc()

    def compute_crc(self) -> int:
        MODES_POLY = 0xFFF409
        crc = 0
        for byte in self.frame[:11]:

            crc ^= (byte << 16)

            for _ in range(8):

                if crc & 0x800000:
                    crc = ((crc << 1) ^ MODES_POLY) & 0xFFFFFF
                else:
                    crc = (crc << 1) & 0xFFFFFF

        return crc

    def __str__(self):
        return f"DF: {self.DF}, CA: {self.CA.name}, ICAO: {self.ICAO:06X}, Message: {self.message}, CRC_checked: {self.valid}"

    def __repr__(self) -> str:
        return self.__str__()


def main():
    print("FlightRadar started")

    samples = [generate_adsb_frame() for _ in range(20)]
    for sample in samples:
        frame = ADSB_frame(sample)
        print(frame)


if __name__ == "__main__":
    main()
