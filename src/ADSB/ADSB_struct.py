from ADSB.ADSB_constants import *
from math import floor, cos, acos, pi, atan2


# Les classes pour les différents types de messages ADS-B
class ADSB_AIRCRAFT_IDENTIFICATION:
    def __init__(self, message: bytes):
        self.message = message
        self._type_code = ADSB_typeCode((message[0] >> 3) & 0x1F)
        self._CA = message[0] & 0x07
        if self._type_code == ADSB_typeCode.AIRCRAFT_IDENTIFICATION1:
            self.category = ADSB_Category(0)
        elif self._CA == 0:
            self.category = ADSB_Category(1)
        else:
            try:
                self.category = ADSB_Category(
                    self._type_code*10 + self._CA)
            except ValueError:
                self.category = ADSB_Category(1)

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
        self._cpr_format = ADSB_CPRFormat(
            message[2] >> 2 & 0x01)  # 1 bit du troisième octet
        # 2 octets du troisième octet, 8 octets du quatrième octet et 7 octets du cinquième octet
        self._cpr_latitude = ((message[2] & 0x3) << 15 | (
            message[3] & 0xFF) << 7 | (message[4] & 0xFE) >> 1)
        # 1 octet du cinquième octet, 8 octets du sixième octet et 8 octets du septième octet
        self._cpr_longitude = ((message[4] & 0x01) << 16 | (
            message[5] & 0xFF) << 8 | (message[6] & 0xFF))

    def _compute_position(self, reference_position: tuple[float, float], surface: bool = False) -> None:
        Nz = 15
        if surface:
            area_width = 90
        else:
            area_width = 360
        # Latitude
        dLat = area_width / (4 * Nz - self._cpr_format)
        j = floor(reference_position[0] / dLat) + floor(
            0.5 + (reference_position[0] % dLat) / dLat - self._cpr_latitude / (2**17))
        self.latitude = dLat * (j + self._cpr_latitude / (2**17))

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

        dlon = area_width / max(NL(self.latitude) - self._cpr_format, 1)
        m = floor(reference_position[1] / dlon) + floor(
            0.5 + (reference_position[1] % dlon) / dlon - self._cpr_longitude / (2**17))
        self.longitude = dlon * (m + self._cpr_longitude / (2**17))


class ADSB_AIRBORNE_POSITION(ADSB_POSITION):
    def __init__(self, message: bytes, reference_position: tuple[float, float] = LFRB):
        super().__init__(message)
        if self._type_code >= ADSB_typeCode.AIRBORNE_POSITION_BARO_1 and self._type_code <= ADSB_typeCode.AIRBORNE_POSITION_BARO_10:
            self.altitude_reference = ADSB_AltitudeReference.BAROMETRIC
        elif self._type_code >= ADSB_typeCode.AIRBORNE_POSITION_GNSS_1 and self._type_code <= ADSB_typeCode.AIRBORNE_POSITION_GNSS_3:
            self.altitude_reference = ADSB_AltitudeReference.GNSS
        else:
            raise ValueError("Invalid type code for AIRBORNE_POSITION")
        self.surveillance_status = ADSB_PositionSurveillanceStatus(
            (message[0] >> 1) & 0x03)  # 2 bits dans le premier octet
        # 1 bit dans le premier octet
        self.single_antenna = (message[0] & 0x01) == 1
        # 12 bits à partir du deuxième octet et 4 bits du troisième octet
        self._raw_altitude = message[1] << 4 | message[2] >> 4
        self._compute_position(reference_position)
        self._compute_altitude()

    def _compute_altitude(self) -> None:
        if self.altitude_reference == ADSB_AltitudeReference.BAROMETRIC:
            q = self._raw_altitude & 0x10 != 0
            altitude_bits = ((self._raw_altitude >> 5) << 4) | (
                self._raw_altitude & 0x0F)
            if q:
                self.altitude = altitude_bits * 25.0 - 1000
            else:
                self.altitude = altitude_bits * 100.0 - 1000
        elif self.altitude_reference == ADSB_AltitudeReference.GNSS:
            self.altitude = self._raw_altitude * 3.280839895
        else:
            raise ValueError("Invalid altitude reference")

    def __str__(self):
        return f"Altitude Reference: {self.altitude_reference.name}, Surveillance Status: {self.surveillance_status.name}, Single Antenna: {self.single_antenna}, Altitude: {self.altitude}, Time: {self.time}, Computed Latitude: {self.latitude}, Computed Longitude: {self.longitude}"

    def __repr__(self) -> str:
        return self.__str__()


class ADSB_SURFACE_POSITION(ADSB_POSITION):
    def __init__(self, message: bytes, reference_position: tuple[float, float] = LFRB):
        super().__init__(message)
        self._compute_position(reference_position, surface=True)
        # 3 bits dans le premier octet, 4 dans le deuxième octet
        movement = (message[0] & 0x07) << 4 | (message[1] & 0xF0) >> 4
        # 1 bit dans le deuxième octet
        self.ground_track_valid = (message[1] & 0x08) != 0
        # 3 bits dans le deuxième octet, 4 dans le troisième octet
        ground_track = (message[1] & 0x07) << 4 | (message[2] & 0xF0) >> 4
        self.course_over_ground = ground_track * 360 / 128

        if movement == 0:
            self.ground_speed_type = ADSB_GroundSpeedType.NOT_AVAILABLE
            self.ground_speed = 0
        elif movement == 1:
            self.ground_speed_type = ADSB_GroundSpeedType.STOPPED
            self.ground_speed = 0
        elif movement >= 2 and movement <= 8:
            self.ground_speed_type = ADSB_GroundSpeedType.VALID
            self.ground_speed = (movement-2) * 0.125 + 0.125
        elif movement >= 9 and movement <= 12:
            self.ground_speed_type = ADSB_GroundSpeedType.VALID
            self.ground_speed = (movement-9) * 0.25 + 1
        elif movement >= 13 and movement <= 38:
            self.ground_speed_type = ADSB_GroundSpeedType.VALID
            self.ground_speed = (movement-13) * 0.5 + 2
        elif movement >= 39 and movement <= 93:
            self.ground_speed_type = ADSB_GroundSpeedType.VALID
            self.ground_speed = (movement-39) * 1 + 15
        elif movement >= 94 and movement <= 108:
            self.ground_speed_type = ADSB_GroundSpeedType.VALID
            self.ground_speed = (movement-94) * 2 + 70
        elif movement >= 109 and movement <= 123:
            self.ground_speed_type = ADSB_GroundSpeedType.VALID
            self.ground_speed = (movement-109) * 5 + 100
        elif movement == 124:
            self.ground_speed_type = ADSB_GroundSpeedType.VALID
            self.ground_speed = 175
        else:
            self.ground_speed_type = ADSB_GroundSpeedType.RESERVED
            self.ground_speed = 0

    def __str__(self):
        return f"Ground Speed Type: {self.ground_speed_type.name}, Ground Speed: {self.ground_speed} knots, Ground Track Valid: {self.ground_track_valid}, Ground Track: {self.course_over_ground} degrees, Time: {self.time}, Computed Latitude: {self.latitude}, Computed Longitude: {self.longitude}"

    def __repr__(self) -> str:
        return self.__str__()


class ADSB_AIRBORNE_VELOCITY:
    def __init__(self, message: bytes):
        self.message = message
        self._type_code = ADSB_typeCode((message[0] >> 3) & 0x1F)
        if self._type_code != ADSB_typeCode.AIRBORNE_VELOCITY:
            raise ValueError("Invalid type code for AIRBORNE_VELOCITY")

        self.subtype = (message[0] & 0x07)
        self.intent_change = (message[1] & 0x80) != 0
        self.ifr_capable = (message[1] & 0x40) != 0
        self.NUCr = (message[1] & 0x38) >> 3

        if self.subtype == 1 or self.subtype == 2:
            resolution = 1 if self.subtype == 1 else 4

            velocity_to_west = message[1] & 0x04 != 0
            ew_velocity = ((message[1] & 0x03) << 8) | message[2]
            east_velocity = (ew_velocity - 1) * \
                (-1 if velocity_to_west else 1) * resolution

            velocity_to_south = message[3] & 0x80 != 0
            ns_velocity = ((message[3] & 0x7F) << 3) | (message[4] & 0x70) >> 4
            north_velocity = (ns_velocity-1) * \
                (-1 if velocity_to_south else 1) * resolution

            self.ground_speed = (east_velocity**2 + north_velocity**2)**0.5
            self.course_over_ground = (
                (180 / pi) * atan2(east_velocity, north_velocity) if self.ground_speed != 0 else 0) % 360

            self.magnetic_heading = None
            self.air_speed = None
            self.magnetic_heading_available = False
            self.air_speed_type = ADSB_AirspeedType.NOT_AVAILABLE

        elif self.subtype == 3 or self.subtype == 4:
            resolution = 1 if self.subtype == 3 else 4

            self.magnetic_heading_available = message[1] & 0x04 != 0

            if self.magnetic_heading_available:
                magnetic_heading_raw = ((message[1] & 0x03) << 8) | message[2]
                self.magnetic_heading = magnetic_heading_raw * 360 / 1024
            else:
                self.magnetic_heading = None

            self.air_speed_type = ADSB_AirspeedType((message[3] & 0x80) >> 7)
            air_velocity = ((message[3] & 0x7F) << 3) | (
                message[4] & 0x60) >> 5
            self.air_speed = (air_velocity-1) * resolution * 1.0

            self.ground_speed = None
            self.course_over_ground = None

        else:
            raise ValueError("Invalid subtype for AIRBORNE_VELOCITY")

        self.vertical_rate_source = ADSB_VrSource((message[4] & 0x08) >> 3)
        vertical_speed = (message[4] & 0x04) != 0
        vertical_absolute_raw_rate = (
            message[4] & 0x07) << 5 | (message[5] & 0xFC) >> 2
        self.vertical_speed = (1 if vertical_speed else -1) * \
            (vertical_absolute_raw_rate - 1) * 64.0

        gnss_baro_diff_up = (message[6] & 0x80) == 0
        gnss_baro_diff = message[6] & 0x7F
        if gnss_baro_diff == 0:
            self.gnss_baro_diff = 0
            self.gnss_baro_diff_available = False
        else:
            self.gnss_baro_diff = (
                1 if gnss_baro_diff_up else -1) * (gnss_baro_diff - 1) * 25
            self.gnss_baro_diff_available = True

    def __str__(self):
        return f"Subtype: {self.subtype}, Intent Change: {self.intent_change}, IFR Capable: {self.ifr_capable}, Navigation Uncertainty Category: {self.NUCr}, Ground Speed: {self.ground_speed}, Course Over Ground: {self.course_over_ground}, Magnetic Heading: {self.magnetic_heading}, Air Speed: {self.air_speed}, Vertical Rate Source: {self.vertical_rate_source.name}, Vertical Speed: {self.vertical_speed}, GNSS Baro Diff: {self.gnss_baro_diff}"

    def __repr__(self) -> str:
        return self.__str__()


class ADSB_AIRCRAFT_OPERATION_STATUS:
    def __init__(self, message: bytes):
        self.message = message
        self._type_code = ADSB_typeCode((message[0] >> 3) & 0x1F)
        if self._type_code != ADSB_typeCode.AIRCRAFT_OPERATION_STATUS:
            raise ValueError("Invalid type code for AIRCRAFT_OPERATION_STATUS")

        self.subtype = ADSB_OpStatusType(message[0] & 0x07)
        if self.subtype not in (ADSB_OpStatusType.AIRBORNE, ADSB_OpStatusType.SURFACE):
            raise ValueError("Invalid subtype for AIRCRAFT_OPERATION_STATUS")

        capacity_class = (message[1] << 8) | message[2]
        if self.subtype == ADSB_OpStatusType.AIRBORNE:
            self.airborne_capacity = ADSB_AirborneCapacity(capacity_class)
            self.surface_capacity = None
            self.length_width_code = None
        else:
            self.surface_capacity = ADSB_SurfaceCapacity(
                (capacity_class & 0xFFF0) >> 4)
            self.length_width_code = ADSB_LengthWidthCode(
                capacity_class & 0x0F)
            self.airborne_capacity = None

        operation_mode_codes = (message[3] << 8) | message[4]

        if self.subtype == ADSB_OpStatusType.AIRBORNE:
            self.airborne_om = ADSB_AirborneOperationalMode(
                operation_mode_codes)
            self.surface_om = None
        else:
            self.surface_om = ADSB_SurfaceOperationalMode(operation_mode_codes)
            self.airborne_om = None

        self.version_number = (message[5] & 0xE0) >> 5
        nic = (message[5] & 0x10) != 0
        if self.version_number == 1:
            self.NICs = nic
            self.NICa = None
        elif self.version_number == 2:
            self.NICa = nic
            self.NICs = None
        else:
            raise ValueError(
                "Invalid version number for AIRCRAFT_OPERATION_STATUS")

        self.NACp = message[5] & 0x0F
        altitude_quality = (message[6] & 0xC0) >> 6
        if self.subtype == ADSB_OpStatusType.AIRBORNE:
            self.gva = altitude_quality
        else:
            self.gva = None
        self.sil = (message[6] & 0x30) >> 4
        bit53 = (message[6] & 0x08) >> 3
        if self.subtype == ADSB_OpStatusType.AIRBORNE:
            self.baro_integrity = bit53
            self.track_angle_heading = None
        elif self.subtype == ADSB_OpStatusType.SURFACE:
            self.baro_integrity = None
            self.track_angle_heading = ADSB_TrackAngleHeading(bit53)

        self.horizontal_reference = ADSB_HorizontalReference(
            (message[6] & 0x04) >> 2)

        silsupp = (message[6] & 0x02) >> 1
        if self.version_number == 2:
            self.SILSupp = silsupp
        else:
            self.SILSupp = None

    def __str__(self):
        return f"Subtype: {self.subtype.name}, Airborne Capacity: {self.airborne_capacity}, Surface Capacity: {self.surface_capacity}, Length Width Code: {self.length_width_code}, Airborne OM: {self.airborne_om}, Surface OM: {self.surface_om}, Version Number: {self.version_number}, NICs: {self.NICs}, NICa: {self.NICa}, NACp: {self.NACp}, GVA: {self.gva}, SIL: {self.sil}, Baro Integrity: {self.baro_integrity if self.subtype == ADSB_OpStatusType.AIRBORNE and self.version_number == 1 else 'N/A'}, Track Angle Heading: {self.track_angle_heading if self.subtype == ADSB_OpStatusType.SURFACE and self.version_number == 1 else 'N/A'}, Horizontal Reference: {self.horizontal_reference.name}, SILSupp: {self.SILSupp if self.version_number == 2 else 'N/A'}"

    def __repr__(self) -> str:
        return self.__str__()


class ADSB_AIRCRAFT_STATUS:
    def __init__(self, message: bytes):
        self.message = message
        self._type_code = ADSB_typeCode((message[0] >> 3) & 0x1F)

        if self._type_code != ADSB_typeCode.AIRCRAFT_STATUS:
            raise ValueError("Invalid type code for AIRCRAFT_STATUS")

        self.subtype = ADSB_AircraftStatusType(message[0] & 0x07)

        if self.subtype not in (ADSB_AircraftStatusType.EMERGENCY, ADSB_AircraftStatusType.TCAS_RA):
            raise ValueError("Invalid subtype for AIRCRAFT_STATUS")

        if self.subtype == ADSB_AircraftStatusType.EMERGENCY:
            self.emergency_state = ADSB_EmergencyState(
                (message[1] & 0xE0) >> 5)

            mode_a_raw = (((message[1] & 0x1F) << 8) | message[2]) & 0x0FFF

            a = (mode_a_raw >> 9) & 0x07
            b = (mode_a_raw >> 6) & 0x07
            c = (mode_a_raw >> 3) & 0x07
            d = mode_a_raw & 0x07

            self.squawk = f"{a}{b}{c}{d}"

            self.tcas = None
        elif self.subtype == ADSB_AircraftStatusType.TCAS_RA:
            self.tcas = message[1:]
            self.emergency_state = None
            self.squawk = None


class ADSB_TARGET_STATE_AND_STATUS:
    def __init__(self, message: bytes):
        self.message = message
        self._type_code = ADSB_typeCode((message[0] >> 3) & 0x1F)
        if self._type_code != ADSB_typeCode.TARGET_STATE_AND_STATUS:
            raise ValueError("Invalid type code for TARGET_STATE_AND_STATUS")

        self.subtype = (message[0] & 0x06) >> 1
        self.SILSupp = (message[0] & 0x01) == 1
        altitude_type = (message[1] & 0x80) >> 7
        altitude = ((message[1] & 0x7F) << 5) | ((message[2] & 0xF8) >> 3)

        if altitude == 0:
            self.fcu_altitude = None
            self.fms_altitude = None
        elif altitude_type == 0:  # FCU
            self.fcu_altitude = (altitude-1) * 32
            self.fms_altitude = None
        else:  # FMS
            self.fms_altitude = (altitude-1) * 32
            self.fcu_altitude = None

        pressure_setting = ((message[2] & 0x07) <<
                            6 | (message[3] & 0xFC) >> 2)
        if pressure_setting == 0:
            self.pressure_setting = None
        else:
            self.pressure_setting = (pressure_setting-1) * 0.8 + 800

        self.selected_heading_valid = ((message[3] & 0x02) >> 1) == 1
        selected_heading_negative = (message[3] & 0x01) == 1
        selected_heading = message[4]
        if self.selected_heading_valid:
            if selected_heading_negative:
                self.selected_heading = selected_heading * 0.703125 + 180
            else:
                self.selected_heading = selected_heading * 0.703125
        else:
            self.selected_heading = None

        self.NACp = (message[5] & 0xF0) >> 4
        self.NICb = (message[5] & 0x08) >> 3
        self.sil = (message[5] & 0x06) >> 1

        if self.subtype == 1:
            self._parse_automodes_st1()
        else:
            self._parse_automodes_st2()
        

    def _parse_automodes_st1(self):

        status = (self.message[5] & 0x03) << 5 | (self.message[6] & 0xF8) >> 3
        self.auto_modes = ADSB_TargetStateAndStatusModes(status)
        self.auto_modes_valid = self.auto_modes.FCU_MODE_BIT

        if not self.auto_modes_valid:
            self.auto_modes = ADSB_TargetStateAndStatusModes(0)

    def _parse_automodes_st2(self):
        # Bits restants de message[5] : réservés (0x03) — ignorés
        # message[6] bits 7..2 : autopilot, VNAV, alt_hold, approach, TCAS, LNAV
        raw = (self.message[6] & 0xFC) >> 2
        # bit 7 = FCU status (validité), absent en ST2 → on considère toujours valide
        autopilot  = (raw >> 5) & 0x01
        vnav       = (raw >> 4) & 0x01
        alt_hold   = (raw >> 3) & 0x01
        approach   = (raw >> 2) & 0x01
        tcas       = (raw >> 1) & 0x01
        lnav       = (raw >> 0) & 0x01
        
        # Reconstruit un champ compatible avec ADSB_TargetStateAndStatusModes
        # en adaptant au mapping de tes flags existants
        self.auto_modes = ADSB_TargetStateAndStatusModes.from_st2(
            autopilot=autopilot,
            vnav=vnav,
            alt_hold=alt_hold,
            approach=approach,
            tcas=tcas,
            lnav=lnav,
        )
        self.auto_modes_valid = True  # ST2 n'a pas de bit de validité FCU séparé


class ADSB_RESERVED:
    def __init__(self, message: bytes):
        self.message = message
        self._type_code = ADSB_typeCode((message[0] >> 3) & 0x1F)


# Classe pour représenter un message ADS-B complet (champ ME), avec décodage du type de message et des données associées

class ADSB_message():
    def __init__(self, message: bytes, force_reserve=False) -> None:
        self.message = message

        if force_reserve:
            self.data = ADSB_RESERVED(message)
            self.type_code = ADSB_typeCode(0)
            self.type_code_reduced = ADSB_typeCodeReduced.RESERVED
            return

        self.type_code = ADSB_typeCode((message[0] >> 3) & 0x1F)
        if self.type_code in [ADSB_typeCode.AIRCRAFT_IDENTIFICATION1, ADSB_typeCode.AIRCRAFT_IDENTIFICATION2, ADSB_typeCode.AIRCRAFT_IDENTIFICATION3, ADSB_typeCode.AIRCRAFT_IDENTIFICATION4]:
            self.data = ADSB_AIRCRAFT_IDENTIFICATION(message)
            self.type_code_reduced = ADSB_typeCodeReduced.AIRCRAFT_IDENTIFICATION
        elif self.type_code >= ADSB_typeCode.AIRBORNE_POSITION_BARO_1 and self.type_code <= ADSB_typeCode.AIRBORNE_POSITION_BARO_10 or self.type_code >= ADSB_typeCode.AIRBORNE_POSITION_GNSS_1 and self.type_code <= ADSB_typeCode.AIRBORNE_POSITION_GNSS_3:
            self.data = ADSB_AIRBORNE_POSITION(message)
            self.type_code_reduced = ADSB_typeCodeReduced.AIRBORNE_POSITION
        elif self.type_code >= ADSB_typeCode.SURFACE_POSITION1 and self.type_code <= ADSB_typeCode.SURFACE_POSITION4:
            self.data = ADSB_SURFACE_POSITION(message)
            self.type_code_reduced = ADSB_typeCodeReduced.SURFACE_POSITION
        elif self.type_code == ADSB_typeCode.AIRBORNE_VELOCITY:
            self.data = ADSB_AIRBORNE_VELOCITY(message)
            self.type_code_reduced = ADSB_typeCodeReduced.AIRBORNE_VELOCITY
        elif self.type_code == ADSB_typeCode.AIRCRAFT_OPERATION_STATUS:
            self.data = ADSB_AIRCRAFT_OPERATION_STATUS(message)
            self.type_code_reduced = ADSB_typeCodeReduced.AIRCRAFT_OPERATION_STATUS
        elif self.type_code == ADSB_typeCode.AIRCRAFT_STATUS:
            self.data = ADSB_AIRCRAFT_STATUS(message)
            self.type_code_reduced = ADSB_typeCodeReduced.AIRCRAFT_STATUS
        elif self.type_code == ADSB_typeCode.TARGET_STATE_AND_STATUS:
            self.data = ADSB_TARGET_STATE_AND_STATUS(message)
            self.type_code_reduced = ADSB_typeCodeReduced.TARGET_STATE_AND_STATUS
        else:
            self.data = ADSB_RESERVED(message)
            self.type_code_reduced = ADSB_typeCodeReduced.RESERVED

    def __str__(self) -> str:
        return f"Type Code: {self.type_code.name}, Data: {self.data}"

    def __repr__(self) -> str:
        return self.__str__()

# Classe pour représenter un message ADS-B complet (champs DF, CA, ICAO, ME, CRC), avec décodage du type de message et des données associées, ainsi que vérification du CRC


class ADSB_frame:
    def __init__(self, frame: bytes):
        self.frame = frame
        self.size = len(frame)
        if self.size not in (7, 14):
            raise ValueError("Frame must be 7 or 14 bytes long")

        self.received_crc = (
            self.frame[-3] << 16) | (self.frame[-2] << 8) | self.frame[-1]

        self.DF = (frame[0] >> 3) & 0x1F        
        

        if self.size == 14:
            self.CA = ADSB_Capability(frame[0] & 0x07)
            self.ICAO = ((frame[1] << 16) | (frame[2] << 8) | frame[3])
            self.raw_message = frame[4:-3]
            self._verify_crc()  
            if self.valid:
                self.message = ADSB_message(self.raw_message)
            else:
                self.message = ADSB_message(self.raw_message, force_reserve=True)
        else:
            self.CA = None
            self.ICAO = self._compute_crc() ^ self.received_crc
            self.raw_message = frame[2:-3]
            self._verify_crc()                      
            # Short messages are not managed
            self.message = ADSB_message(self.raw_message, force_reserve=True)
        
    def _compute_crc(self, ) -> int:
        MODES_POLY = 0xFFF409
        crc = 0
        data = self.frame[:-3]
        for byte in data:

            crc ^= (byte << 16)

            for _ in range(8):

                if crc & 0x800000:
                    crc = ((crc << 1) ^ MODES_POLY) & 0xFFFFFF
                else:
                    crc = (crc << 1) & 0xFFFFFF

        return crc

    def _verify_crc(self) -> None:
        computed = self._compute_crc()
        if self.size == 14:
            diff = computed ^ self.received_crc
            self.valid = diff == 0
        else:  # Cannot check CRC on short messages.
            self.valid = self.ICAO != 0

    def __str__(self):
        return f"DF: {self.DF}, CA: {self.CA.name if self.CA else None}, ICAO: {self.ICAO:06X}, Message: {self.message}, CRC_checked: {self.valid}"

    def __repr__(self) -> str:
        return self.__str__()
