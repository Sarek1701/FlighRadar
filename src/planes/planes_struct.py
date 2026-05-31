from ADSB.ADSB_constants import *
from ADSB.ADSB_struct import ADSB_frame
from time import gmtime

class airplane():
    def __init__(self, ads: ADSB_frame| None = None) -> None:
        self.ADSB_Capability: ADSB_Capability | None = None
        self.ICAO: bytes | None = None
        self.category: ADSB_Category | None = None
        self.callsign: str |None = None
        self.latitude : float| None = None
        self.longitude: float |None = None
        self.altitude : float | None = None
        self.course_over_ground: float |None = None
        self.ground_speed: float | None = None
        self.magnetic_heading: float | None = None
        self.airspeed: float | None = None
        self.vertical_speed: float | None = None
        self.airborne_capacity: ADSB_AirborneCapacity | None = None
        self.surface_capacity: ADSB_SurfaceCapacity | None = None
        self.length_width_code: ADSB_LengthWidthCode | None = None
        self.airborne_om : ADSB_AirborneOperationalMode | None = None
        self.surface_om : ADSB_SurfaceOperationalMode | None = None
        self.emergency_state: ADSB_EmergencyState | None = None
        self.squawk : str | None = None
        self.selected_altitude: float | None = None
        self.pressure_setting: float | None = None
        self.selected_heading: float | None = None
        self.automodes: ADSB_TargetStateAndStatusModes | None = None
        self.last_update = gmtime(0)




