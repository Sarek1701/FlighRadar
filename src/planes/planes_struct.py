from ADSB.ADSB_constants import *
from ADSB.ADSB_struct import (
    ADSB_frame,
    ADSB_AIRCRAFT_IDENTIFICATION,
    ADSB_AIRBORNE_POSITION,
    ADSB_SURFACE_POSITION,
    ADSB_AIRBORNE_VELOCITY,
    ADSB_AIRCRAFT_OPERATION_STATUS,
    ADSB_AIRCRAFT_STATUS,
    ADSB_TARGET_STATE_AND_STATUS,
    ADSB_RESERVED,
)
from time import gmtime

class airplane():
    def __init__(self, icao: int,ads: ADSB_frame| None = None) -> None:
        self.ADSB_Capability: ADSB_Capability | None = None
        self.ICAO: int | None = icao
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

        if ads is not None:
            self.update_from_adsb_frame(ads)

    def update_from_adsb_frame(self, ads: ADSB_frame) -> None:
        if not ads.valid:
            return None
        
        message_data = ads.message.data
        if isinstance(message_data, ADSB_AIRCRAFT_IDENTIFICATION):
            self._update_aircraft_identification(message_data)
        elif isinstance(message_data, ADSB_AIRBORNE_POSITION):
            self._update_airborne_position(message_data)
        elif isinstance(message_data, ADSB_SURFACE_POSITION):
            self._update_surface_position(message_data)
        elif isinstance(message_data, ADSB_AIRBORNE_VELOCITY):
            self._update_airborne_velocity(message_data)
        elif isinstance(message_data, ADSB_AIRCRAFT_OPERATION_STATUS):
            self._update_aircraft_operation_status(message_data)
        elif isinstance(message_data, ADSB_AIRCRAFT_STATUS):
            self._update_aircraft_status(message_data)
        elif isinstance(message_data, ADSB_TARGET_STATE_AND_STATUS):
            self._update_target_state_and_status(message_data)
        else:
            self._update_reserved(message_data)

    def _update_aircraft_identification(self, message: ADSB_AIRCRAFT_IDENTIFICATION) -> None:
        self.category = message.category
        self.callsign = message.callsign
        self.last_update = gmtime()

    def _update_airborne_position(self, message: ADSB_AIRBORNE_POSITION) -> None:
        self.latitude = message.latitude
        self.longitude = message.longitude
        self.altitude = message.altitude
        self.last_update = gmtime()

    def _update_surface_position(self, message: ADSB_SURFACE_POSITION) -> None:
        self.latitude = message.latitude
        self.longitude = message.longitude
        self.course_over_ground = message.course_over_ground
        self.ground_speed = message.ground_speed
        self.last_update = gmtime()

    def _update_airborne_velocity(self, message: ADSB_AIRBORNE_VELOCITY) -> None:
        self.ground_speed = message.ground_speed
        self.course_over_ground = message.course_over_ground
        self.magnetic_heading = message.magnetic_heading
        self.airspeed = message.air_speed
        self.vertical_speed = message.vertical_speed
        self.last_update = gmtime()

    def _update_aircraft_operation_status(self, message: ADSB_AIRCRAFT_OPERATION_STATUS) -> None:
        self.airborne_capacity = message.airborne_capacity
        self.surface_capacity = message.surface_capacity
        self.length_width_code = message.length_width_code
        self.airborne_om = message.airborne_om
        self.surface_om = message.surface_om
        self.last_update = gmtime()

    def _update_aircraft_status(self, message: ADSB_AIRCRAFT_STATUS) -> None:
        self.emergency_state = message.emergency_state
        self.squawk = message.squawk
        self.last_update = gmtime()

    def _update_target_state_and_status(self, message: ADSB_TARGET_STATE_AND_STATUS) -> None:
        self.selected_altitude = message.fcu_altitude if message.fcu_altitude is not None else message.fms_altitude
        self.pressure_setting = message.pressure_setting
        self.selected_heading = message.selected_heading
        self.automodes = message.auto_modes
        self.last_update = gmtime()

    def _update_reserved(self, message: ADSB_RESERVED) -> None:
        self.last_update = gmtime()


class airplane_manager():
    def __init__(self) -> None:
        self.airplanes: dict[int, airplane] = {}

    def update_from_adsb_frame(self, ads: ADSB_frame) -> None:
        if not ads.valid:
            return None
        
        icao = ads.ICAO
        
        if icao not in self.airplanes:
            self.airplanes[icao] = airplane(icao=icao)
        
        self.airplanes[icao].update_from_adsb_frame(ads)