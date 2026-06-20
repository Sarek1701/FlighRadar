from enum import IntEnum


# LFRB = (48.4477, -4.4184) #Position de référence pour le calcul de la position à partir du format CPR à Brest
# Position de référence pour le calcul de la position à partir du format CPR à Paris
LFRB = (48.4477, -4.4184)


class ADSB_VrSource(IntEnum):
    GNSS = 0
    BARO = 1


class ADSB_AirspeedType(IntEnum):
    INDICATED_AIRSPEED = 0
    TRUE_AIRSPEED = 1
    NOT_AVAILABLE = 2


class ADSB_Capability(IntEnum):
    LEVEL1 = 0
    RESERVED1 = 1
    RESERVED2 = 2
    RESERVED3 = 3
    LEVEL2_GROUND = 4
    LEVEL2_AIRBORNE = 5
    LEVEL2_AIR_GND = 6
    DOWNLINK0 = 7


class ADSB_typeCode(IntEnum):
    RESERVED0 = 0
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


class ADSB_typeCodeReduced(IntEnum):
    RESERVED = 0
    AIRCRAFT_IDENTIFICATION = 1
    SURFACE_POSITION = 2
    AIRBORNE_POSITION = 3
    AIRBORNE_VELOCITY = 4
    AIRCRAFT_STATUS = 5
    TARGET_STATE_AND_STATUS = 6
    AIRCRAFT_OPERATION_STATUS = 7


class ADSB_CPRFormat(IntEnum):
    EVEN = 0
    ODD = 1


class ADSB_AltitudeReference(IntEnum):
    BAROMETRIC = 0
    GNSS = 1


class ADSB_PositionSurveillanceStatus(IntEnum):
    NO_CONDITION = 0
    PERMANENT_ALERT = 1
    TEMPORARY_ALERT = 2
    SPI_CONDITION = 3


class ADSB_Category(IntEnum):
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


class ADSB_GroundSpeedType(IntEnum):
    NOT_AVAILABLE = 0
    STOPPED = 1
    RESERVED = 2
    VALID = 3


class ADSB_OpStatusType(IntEnum):
    AIRBORNE = 0
    SURFACE = 1
    RESERVED1 = 2
    RESERVED2 = 3
    RESERVED3 = 4
    RESERVED4 = 5
    RESERVED5 = 6
    RESERVED6 = 7


class ADSB_HorizontalReference(IntEnum):
    TRUE_NORTH = 0
    MAGNETIC_NORTH = 1


class ADSB_AirborneCapacity:
    def __init__(self, value: int):
        self.value = value

    @property
    def ACAS(self) -> bool:
        return bool(self.value & (1 << 15))

    @property
    def CDTI(self) -> bool:
        return bool(self.value & (1 << 14))

    @property
    def ARV(self) -> bool:
        return bool(self.value & (1 << 13))

    @property
    def TS(self) -> bool:
        return bool(self.value & (1 << 12))

    @property
    def TC(self) -> bool:
        return bool(self.value & (1 << 11))

    @property
    def UAT_IN(self) -> bool:
        return bool(self.value & (1 << 10))

    @property
    def POA(self) -> bool:
        return bool(self.value & (1 << 9))

    @property
    def B2_LOW(self) -> bool:
        return bool(self.value & (1 << 8))

    @property
    def NACV(self) -> bool:
        return bool(self.value & (1 << 7))

    @property
    def NIC_BARO(self) -> bool:
        return bool(self.value & (1 << 6))

    @property
    def SIL_SUP(self) -> bool:
        return bool(self.value & (1 << 5))


class ADSB_AirborneOperationalMode:
    def __init__(self, value: int):
        self.value = value

    @property
    def TCAS_RA_ACTIVE(self) -> bool:
        return bool(self.value & (1 << 13))

    @property
    def IDENT_SWITCH_ACTIVE(self) -> bool:
        return bool(self.value & (1 << 12))

    @property
    def ATC_SERVICES(self) -> bool:
        return bool(self.value & (1 << 11))

    @property
    def SINGLE_ANTENNA(self) -> bool:
        return bool(self.value & (1 << 10))


class ADSB_SurfaceCapacity:
    def __init__(self, value: int):
        self.value = value

    @property
    def POA(self) -> bool:
        return bool(self.value & (1 << 11))

    @property
    def CDTI(self) -> bool:
        return bool(self.value & (1 << 10))

    @property
    def B2_LOW(self) -> bool:
        return bool(self.value & (1 << 9))

    @property
    def UAT_IN(self) -> bool:
        return bool(self.value & (1 << 8))

    @property
    def NACV(self) -> bool:
        return bool(self.value & (1 << 7))

    @property
    def NIC_C(self) -> bool:
        return bool(self.value & (1 << 6))


class ADSB_SurfaceOperationalMode:
    def __init__(self, value: int):
        self.value = value

    @property
    def IDENT_SWITCH_ACTIVE(self) -> bool:
        return bool(self.value & (1 << 12))

    @property
    def SINGLE_ANTENNA(self) -> bool:
        return bool(self.value & (1 << 10))


class ADSB_LengthWidthCode(IntEnum):
    NO_INFORMATION = 0
    L15_W23 = 1
    L25_W28 = 2
    L25_W34 = 3
    L35_W33 = 4
    L35_W38 = 5
    L45_W39 = 6
    L45_W45 = 7
    L55_W45 = 8
    L55_W52 = 9
    L65_W59 = 10
    L65_W67 = 11
    L75_W72 = 12
    L75_W80 = 13
    L85_W80 = 14
    L85_W90 = 15


class ADSB_TrackAngleHeading(IntEnum):
    GND_TRACK_ANGLE = 0
    HEADING = 1


class ADSB_AircraftStatusType(IntEnum):
    RESERVED1 = 0
    EMERGENCY = 1
    TCAS_RA = 2
    RESERVED2 = 3
    RESERVED3 = 4
    RESERVED4 = 5
    RESERVED5 = 6
    RESERVED6 = 7


class ADSB_EmergencyState(IntEnum):
    NO_EMERGENCY = 0
    GENERAL_EMERGENCY = 1
    LIFEGUARD_MEDICAL = 2
    MINIMUM_FUEL = 3
    NO_COMMUNICATIONS = 4
    UNLAWFUL_INTERFERENCE = 5
    DOWNED_AIRCRAFT = 6
    RESERVED = 7


class ADSB_TargetStateAndStatusModes():
    def __init__(self, value: int, lnav: bool = False):
        self.value = value
        self._lnav = lnav
    
    @classmethod
    def from_st2(cls, autopilot: int, vnav: int, alt_hold: int, approach: int, tcas: int, lnav: int) -> "ADSB_TargetStateAndStatusModes":
        """
        ST2 n'a pas de FCU_MODE_BIT ni d'ADSR_FLAG.
        On force FCU_MODE_BIT=1 (validité implicite) et ADSR_FLAG=0.
        LNAV est stocké dans un attribut dédié, hors du champ value.
        """
        value = (
            (1       << 6) |  # FCU_MODE_BIT forcé à True
            (autopilot << 5) |
            (vnav      << 4) |
            (alt_hold  << 3) |
            (approach  << 2) |
            (0         << 1) |  # ADSR_FLAG absent en ST2
            (tcas      << 0)
        )
        obj = cls(value, lnav = lnav==1)
        return obj

    @property
    def FCU_MODE_BIT(self) -> bool:
        return bool(self.value & (1 << 6))

    @property
    def AUTOPILOT_ENGAGED(self) -> bool:
        return bool(self.value & (1 << 5))

    @property
    def VNAV_ENGAGED(self) -> bool:
        return bool(self.value & (1 << 4))

    @property
    def ALT_HOLD_MODE(self) -> bool:
        return bool(self.value & (1 << 3))

    @property
    def APPROACH_MODE(self) -> bool:
        return bool(self.value & (1 << 2))

    @property
    def ADSR_FLAG(self) -> bool:
        return bool(self.value & (1 << 1))

    @property
    def TCAS_OP(self) -> bool:
        return bool(self.value & (1 << 0))
    
    @property
    def LNAV_ENGAGED(self) -> bool:
        """Présent uniquement en ST2, False par défaut en ST1."""
        return self._lnav
