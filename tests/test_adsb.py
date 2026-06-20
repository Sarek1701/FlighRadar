from pytest import raises # type: ignore

from ADSB.ADSB_struct import *
from ADSB.ADSB_constants import *


def _hex_to_bytes(hex_str: str) -> bytes:
    """Helper to convert a hex string (no spaces) into bytes."""
    return bytes.fromhex(hex_str)


def test_target_state_and_status():
    MSG_HEX = "EA25249B5CAB88"
    msg = _hex_to_bytes(MSG_HEX)

    obj = ADSB_TARGET_STATE_AND_STATUS(msg)
    assert obj.subtype == 1
    assert obj.SILSupp == 0
    assert obj.fcu_altitude == 37984
    assert obj.fms_altitude is None
    assert obj.pressure_setting is not None
    assert round(obj.pressure_setting, 1) == 1034.4
    assert obj.selected_heading_valid is True
    assert obj.selected_heading
    assert round(obj.selected_heading, 2) == 244.69
    assert obj.NACp == 10
    assert obj.NICb == 1
    assert obj.sil == 1
    assert obj.auto_modes_valid is True
    assert obj.auto_modes.FCU_MODE_BIT is True
    assert obj.auto_modes.AUTOPILOT_ENGAGED is True
    assert obj.auto_modes.VNAV_ENGAGED is True
    assert obj.auto_modes.ALT_HOLD_MODE is False
    assert obj.auto_modes.APPROACH_MODE is False
    assert obj.auto_modes.TCAS_OP is True


def test_aircraft_status_emergency():
    MSG_HEX = "E12FC000000000"
    msg = _hex_to_bytes(MSG_HEX)

    obj = ADSB_AIRCRAFT_STATUS(msg)

    assert obj.subtype == ADSB_AircraftStatusType.EMERGENCY
    assert obj.emergency_state is not None
    assert obj.emergency_state == ADSB_EmergencyState.GENERAL_EMERGENCY
    assert obj.squawk is not None
    assert obj.squawk == "7700"
    assert obj.tcas is None  # Example: from mode-s.org


def test_aircraft_status_tacs():
    MSG_HEX = "E2A5C3F07D1284"
    msg = _hex_to_bytes(MSG_HEX)

    obj = ADSB_AIRCRAFT_STATUS(msg)

    assert obj.subtype == ADSB_AircraftStatusType.TCAS_RA
    assert obj.emergency_state is None
    assert obj.squawk is None
    assert obj.tcas is not None
    assert obj.tcas == _hex_to_bytes(MSG_HEX[2:])  # Example: from mode-s.org


def test_aircraft_operation_status_v1():
    MSG_HEX = "F8D800060038B8"
    msg = _hex_to_bytes(MSG_HEX)

    obj = ADSB_AIRCRAFT_OPERATION_STATUS(msg)

    assert obj.subtype == ADSB_OpStatusType.AIRBORNE
    assert obj.surface_capacity is None
    assert obj.length_width_code is None
    assert obj.airborne_capacity is not None
    assert obj.airborne_capacity.ACAS is True
    assert obj.airborne_capacity.CDTI is True
    assert obj.airborne_capacity.ARV is False
    assert obj.airborne_capacity.TS is True
    assert obj.airborne_capacity.TC is True
    assert obj.airborne_capacity.UAT_IN is False
    assert obj.airborne_capacity.POA is False
    assert obj.airborne_capacity.B2_LOW is False
    assert obj.airborne_capacity.NACV is False
    assert obj.airborne_capacity.NIC_BARO is False
    assert obj.airborne_capacity.SIL_SUP is False
    assert obj.surface_om is None
    assert obj.airborne_om is not None
    assert obj.airborne_om.TCAS_RA_ACTIVE is False
    assert obj.airborne_om.IDENT_SWITCH_ACTIVE is False
    assert obj.airborne_om.ATC_SERVICES is False
    assert obj.airborne_om.SINGLE_ANTENNA is True
    assert obj.version_number == 1
    assert obj.NICs == True
    assert obj.NICa == None
    assert obj.NACp == 8
    assert obj.gva == 2
    assert obj.sil == 3
    assert obj.baro_integrity is not None
    assert obj.baro_integrity == 1
    assert obj.track_angle_heading == None
    assert obj.horizontal_reference == ADSB_HorizontalReference.TRUE_NORTH
    assert obj.SILSupp is None


def test_aircraft_operation_status_v2():
    MSG_HEX = "F9C80516145A3E"
    msg = _hex_to_bytes(MSG_HEX)

    obj = ADSB_AIRCRAFT_OPERATION_STATUS(msg)

    assert obj.subtype == ADSB_OpStatusType.SURFACE
    assert obj.airborne_capacity is None
    assert obj.surface_capacity is not None
    assert obj.surface_capacity.POA is True
    assert obj.surface_capacity.CDTI is True
    assert obj.surface_capacity.B2_LOW is False
    assert obj.surface_capacity.UAT_IN is False
    assert obj.surface_capacity.NACV is True
    assert obj.surface_capacity.NIC_C is False
    assert obj.length_width_code is not None
    assert obj.length_width_code == ADSB_LengthWidthCode.L35_W38
    assert obj.airborne_om is None
    assert obj.surface_om is not None
    assert obj.surface_om.IDENT_SWITCH_ACTIVE is True
    assert obj.surface_om.SINGLE_ANTENNA is True
    assert obj.version_number == 2
    assert obj.NICs is None
    assert obj.NICa is not None
    assert obj.NICa == True
    assert obj.NACp == 10
    assert obj.gva is None
    assert obj.sil == 3
    assert obj.baro_integrity is None
    assert obj.track_angle_heading is not None
    assert obj.track_angle_heading == ADSB_TrackAngleHeading.HEADING
    assert obj.horizontal_reference == ADSB_HorizontalReference.MAGNETIC_NORTH
    assert obj.SILSupp is not None
    assert obj.SILSupp == 1


def test_airborne_velocity_subtype1():
    MSG_HEX = "99440994083817"
    msg = _hex_to_bytes(MSG_HEX)

    obj = ADSB_AIRBORNE_VELOCITY(msg)

    assert obj.subtype == 1
    assert obj.intent_change is False
    assert obj.ifr_capable is True
    assert obj.NUCr == 0
    assert obj.air_speed_type == ADSB_AirspeedType.NOT_AVAILABLE
    assert obj.ground_speed is not None
    assert round(obj.ground_speed, 1) == 159.2
    assert obj.course_over_ground is not None
    assert round(obj.course_over_ground, 2) == 182.88
    assert obj.magnetic_heading is None
    assert obj.magnetic_heading_available is False
    assert obj.air_speed is None
    assert obj.vertical_rate_source == ADSB_VrSource.BARO
    assert obj.vertical_speed == -832
    assert obj.gnss_baro_diff == 550
    assert obj.gnss_baro_diff_available is True


def test_airborne_velocity_subtype3():
    MSG_HEX = "9B06B6AF189400"
    msg = _hex_to_bytes(MSG_HEX)

    obj = ADSB_AIRBORNE_VELOCITY(msg)

    assert obj.subtype == 3
    assert obj.intent_change is False
    assert obj.ifr_capable is False
    assert obj.NUCr == 0
    assert obj.air_speed_type == ADSB_AirspeedType.TRUE_AIRSPEED
    assert obj.ground_speed is None
    assert obj.course_over_ground is None
    assert obj.magnetic_heading is not None
    assert obj.magnetic_heading_available is True
    assert round(obj.magnetic_heading, 2) == 243.98
    assert obj.air_speed is not None
    assert obj.air_speed == 375
    assert obj.vertical_rate_source == ADSB_VrSource.BARO
    assert obj.vertical_speed == -2304
    assert obj.gnss_baro_diff == 0
    assert obj.gnss_baro_diff_available is False


def test_airborne_position_barometric():
    MSG_HEX = "58C382D690C8AC"
    REFERENCE_POSITION = (52.258, 3.918)  # Example: from mode-s.org
    msg = _hex_to_bytes(MSG_HEX)

    obj = ADSB_AIRBORNE_POSITION(msg, reference_position=REFERENCE_POSITION)

    assert obj.altitude_reference.name == "BAROMETRIC"
    assert obj.altitude == 38000  # Example: from mode-s.org
    assert round(obj.latitude, 5) == 52.25720
    assert round(obj.longitude, 5) == 3.91937


def test_airborne_position_gnss():
    MSG_HEX = "A03922D690C8AC"
    REFERENCE_POSITION = (52.258, 3.918)  # Example: from mode-s.org
    msg = _hex_to_bytes(MSG_HEX)

    obj = ADSB_AIRBORNE_POSITION(msg, reference_position=REFERENCE_POSITION)

    assert obj.altitude_reference.name == "GNSS"
    assert round(obj.altitude, 0) == 2999
    assert round(obj.latitude, 5) == 52.25720
    assert round(obj.longitude, 5) == 3.91937


def test_airborne_position_invalid_type_raises():
    MSG_HEX = "10C382D690C8AC"  # Type code 2 (not airborne position)
    msg = _hex_to_bytes(MSG_HEX)

    with raises(ValueError): # type: ignore
        ADSB_AIRBORNE_POSITION(msg)

# AIRCRAFT IDENTIFICATION TESTS


def test_aircraft_identification():
    MSG_HEX = "25046D38DF6820"
    msg = _hex_to_bytes(MSG_HEX)

    obj = ADSB_AIRCRAFT_IDENTIFICATION(msg)

    assert obj.category == ADSB_Category.HEAVY
    assert obj.callsign == "AF4876"


def test_surface_position():
    MSG_HEX = "3A9A153237AEF0"
    REFERENCE_POSITION = (51.990, 4.375)  # Example: from mode-s.org
    msg = _hex_to_bytes(MSG_HEX)

    obj = ADSB_SURFACE_POSITION(msg, reference_position=REFERENCE_POSITION)

    assert obj.ground_speed_type == ADSB_GroundSpeedType.VALID
    assert obj.ground_speed == 17
    assert obj.ground_track_valid is True
    assert round(obj.course_over_ground, 1) == 92.8
    assert round(obj.latitude, 3) == 52.321
    assert round(obj.longitude, 3) == 4.736


def test_adsb_message_decodes():
    MSG_HEX = "3A9A153237AEF0"
    msg = _hex_to_bytes(MSG_HEX)

    obj = ADSB_message(msg)
    assert obj.type_code_reduced == ADSB_typeCodeReduced.SURFACE_POSITION
    assert isinstance(obj.data, ADSB_SURFACE_POSITION)


def test_adsb_frame():
    FRAME_HEX = "8C4841753A9A153237AEF0F275BE"
    frame = _hex_to_bytes(FRAME_HEX)

    obj = ADSB_frame(frame)

    assert obj.DF == 17
    assert obj.CA == ADSB_Capability.LEVEL2_GROUND
    assert obj.ICAO == 0x484175
    assert obj.valid is True
    assert obj.message is not None
    assert obj.message.type_code == ADSB_typeCode.SURFACE_POSITION3


def test_adsb_frame_invalid_crc():
    FRAME_HEX = "8C4841753A9A153237AEF0F275B0"
    frame = _hex_to_bytes(FRAME_HEX)

    obj = ADSB_frame(frame)

    assert obj.DF == 17
    assert obj.CA == ADSB_Capability.LEVEL2_GROUND
    assert obj.ICAO == 0x484175
    assert obj.valid is False
    assert obj.message is not None
    assert obj.message.type_code == ADSB_typeCode.SURFACE_POSITION3

def test_adsb_short_frame():
    FRAME_HEX = "2800098F9F6D65"
    frame = _hex_to_bytes(FRAME_HEX)

    obj = ADSB_frame(frame)

    assert obj.DF == 5
    assert obj.CA == None
    assert obj.ICAO == 0x39D2A3
    assert obj.valid is True
    assert isinstance(obj.message.data, ADSB_RESERVED)
