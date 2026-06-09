
from ADSB.ADSB_constants import *
from ADSB.ADSB_struct import (
	 ADSB_frame,
	 ADSB_message,
	 ADSB_AIRCRAFT_IDENTIFICATION,
	 ADSB_AIRBORNE_POSITION,
	 ADSB_SURFACE_POSITION,
	 ADSB_AIRBORNE_VELOCITY,
	 ADSB_AIRCRAFT_OPERATION_STATUS,
	 ADSB_AIRCRAFT_STATUS,
	 ADSB_TARGET_STATE_AND_STATUS,
	 ADSB_RESERVED
)
from planes.planes_struct import airplane, airplane_manager

def test_airplane_updates_from_aircraft_identification():
	plane = airplane(icao=0x484175)

	identification_message = object().__new__(ADSB_AIRCRAFT_IDENTIFICATION)
	identification_message.category = ADSB_Category.HEAVY
	identification_message.callsign = "CALLSIGN"
	plane._update_aircraft_identification(identification_message) # pyright: ignore[reportPrivateUsage] ok to call private method in test
	assert plane.ICAO == 0x484175
	assert plane.category is not None
	assert plane.callsign is not None
	assert plane.category == ADSB_Category.HEAVY
	assert plane.callsign == "CALLSIGN"
	assert plane.last_update is not None
	assert plane.last_update.tm_year > 1970

def test_airplane_updates_from_airborne_position():
	plane = airplane(icao=0x484175)

	airborne_position_message = object().__new__(ADSB_AIRBORNE_POSITION)
	airborne_position_message.latitude = 48.25
	airborne_position_message.longitude = 4.5
	airborne_position_message.altitude = 3000.0
	plane._update_airborne_position(airborne_position_message) # pyright: ignore[reportPrivateUsage]
	assert plane.ICAO == 0x484175
	assert plane.latitude == 48.25
	assert plane.longitude == 4.5
	assert plane.altitude == 3000.0
	assert plane.last_update is not None
	assert plane.last_update.tm_year > 1970

def test_airplane_updates_from_surface_position():
	plane = airplane(icao=0x484175)

	surface_position_message = object().__new__(ADSB_SURFACE_POSITION)
	surface_position_message.latitude = 48.25
	surface_position_message.longitude = 4.5
	surface_position_message.course_over_ground = 180.0
	surface_position_message.ground_speed = 25.5
	plane._update_surface_position(surface_position_message) # pyright: ignore[reportPrivateUsage]
	assert plane.ICAO == 0x484175
	assert plane.latitude == 48.25
	assert plane.longitude == 4.5
	assert plane.course_over_ground == 180.0
	assert plane.ground_speed == 25.5
	assert plane.last_update is not None
	assert plane.last_update.tm_year > 1970

def test_airplane_updates_from_airborne_velocity():
	plane = airplane(icao=0x484175)

	airborne_velocity_message = object().__new__(ADSB_AIRBORNE_VELOCITY)
	airborne_velocity_message.ground_speed = 450.0
	airborne_velocity_message.course_over_ground = 270.0
	airborne_velocity_message.magnetic_heading = 270.5
	airborne_velocity_message.air_speed = 460.0
	airborne_velocity_message.vertical_speed = 1000.0
	plane._update_airborne_velocity(airborne_velocity_message) # pyright: ignore[reportPrivateUsage]
	assert plane.ICAO == 0x484175
	assert plane.ground_speed == 450.0
	assert plane.course_over_ground == 270.0
	assert plane.magnetic_heading == 270.5
	assert plane.airspeed == 460.0
	assert plane.vertical_speed == 1000.0
	assert plane.last_update is not None
	assert plane.last_update.tm_year > 1970

def test_airplane_updates_from_aircraft_operation_status():
	plane = airplane(icao=0x484175)

	operation_status_message = object().__new__(ADSB_AIRCRAFT_OPERATION_STATUS)
	operation_status_message.airborne_capacity = ADSB_AirborneCapacity(1<<15)
	operation_status_message.surface_capacity = None
	operation_status_message.length_width_code = None
	operation_status_message.airborne_om = ADSB_AirborneOperationalMode(1<<11)
	operation_status_message.surface_om = None
	plane._update_aircraft_operation_status(operation_status_message) # pyright: ignore[reportPrivateUsage]
	assert plane.ICAO == 0x484175
	assert plane.airborne_capacity is not None
	assert plane.airborne_capacity.ACAS is True
	assert plane.airborne_capacity.CDTI is False
	assert plane.airborne_om is not None
	assert plane.airborne_om.ATC_SERVICES is True
	assert plane.surface_capacity is None
	assert plane.last_update is not None
	assert plane.last_update.tm_year > 1970

def test_airplane_updates_from_aircraft_status():
	plane = airplane(icao=0x484175)

	aircraft_status_message = object().__new__(ADSB_AIRCRAFT_STATUS)
	aircraft_status_message.emergency_state = ADSB_EmergencyState.NO_EMERGENCY
	aircraft_status_message.squawk = "1234"
	plane._update_aircraft_status(aircraft_status_message) # pyright: ignore[reportPrivateUsage]
	assert plane.ICAO == 0x484175
	assert plane.emergency_state is not None
	assert plane.squawk is not None
	assert plane.emergency_state == ADSB_EmergencyState.NO_EMERGENCY
	assert plane.squawk == "1234"
	assert plane.last_update is not None
	assert plane.last_update.tm_year > 1970

def test_airplane_updates_from_target_state_and_status():
	plane = airplane(icao=0x484175)

	target_state_message = object().__new__(ADSB_TARGET_STATE_AND_STATUS)
	target_state_message.fcu_altitude = 3000
	target_state_message.fms_altitude = None
	target_state_message.pressure_setting = 1013.25
	target_state_message.selected_heading = 90.0
	target_state_message.auto_modes = ADSB_TargetStateAndStatusModes(0)
	plane._update_target_state_and_status(target_state_message) # pyright: ignore[reportPrivateUsage]
	assert plane.ICAO == 0x484175
	assert plane.selected_altitude == 3000.0
	assert plane.pressure_setting == 1013.25
	assert plane.selected_heading == 90.0
	assert plane.automodes is not None
	assert plane.last_update is not None
	assert plane.last_update.tm_year > 1970

def test_airplane_updates_from_reserved():
	plane = airplane(icao=0x484175)
	original_update = plane.last_update

	reserved_message = object().__new__(ADSB_RESERVED)
	plane._update_reserved(reserved_message) # pyright: ignore[reportPrivateUsage]
	assert plane.ICAO == 0x484175
	assert plane.last_update is not None
	assert plane.last_update.tm_year > 1970
	assert plane.last_update.tm_sec >= original_update.tm_sec
	

def test_airplane_update_with_id():
    MSG_HEX = "25046D38DF6820"
    msg = bytes.fromhex(MSG_HEX)

    ads_frame = object().__new__(ADSB_frame)
    ads_frame.valid = True
    ads_frame.message = ADSB_message(msg)
	
    plane = airplane(icao=0x484175)
    plane.update_from_adsb_frame(ads_frame)
    assert plane.ICAO == 0x484175
    assert plane.category == ADSB_Category.HEAVY
    assert plane.callsign == "AF4876"


def test_airplane_manager_adds_new_plane():
	manager = airplane_manager()
	adsb_frame = object().__new__(ADSB_frame)
	adsb_frame.valid = True
	adsb_frame.ICAO = 0x484175
	adsb_frame.message = object().__new__(ADSB_message)
	adsb_frame.message.data = object().__new__(ADSB_AIRCRAFT_IDENTIFICATION)
	adsb_frame.message.data.category = ADSB_Category.HEAVY
	adsb_frame.message.data.callsign = "NEWPLN"

	manager.update_from_adsb_frame(adsb_frame)
	assert 0x484175 in manager.airplanes
	assert len(manager.airplanes) == 1
	plane = manager.airplanes[0x484175]
	assert plane.callsign == "NEWPLN"
	assert plane.category == ADSB_Category.HEAVY
	assert plane.last_update is not None
	assert plane.last_update.tm_year > 1970


def test_airplane_manager_updates_existing_plane():
	manager = airplane_manager()

	first_frame = object().__new__(ADSB_frame)
	first_frame.valid = True
	first_frame.ICAO = 0x484175
	first_frame.message = object().__new__(ADSB_message)
	first_frame.message.data = object().__new__(ADSB_AIRCRAFT_IDENTIFICATION)
	first_frame.message.data.category = ADSB_Category.MEDIUM1
	first_frame.message.data.callsign = "OLDPLN"

	second_frame = object().__new__(ADSB_frame)
	second_frame.valid = True
	second_frame.ICAO = 0x484175
	second_frame.message = object().__new__(ADSB_message)
	second_frame.message.data = object().__new__(ADSB_AIRCRAFT_IDENTIFICATION)
	second_frame.message.data.category = ADSB_Category.MEDIUM2
	second_frame.message.data.callsign = "UPDATED"

	manager.update_from_adsb_frame(first_frame)
	assert len(manager.airplanes) == 1
	plane = manager.airplanes[0x484175]
	assert plane.callsign == "OLDPLN"
	assert plane.category == ADSB_Category.MEDIUM1

	manager.update_from_adsb_frame(second_frame)
	assert len(manager.airplanes) == 1
	updated_plane = manager.airplanes[0x484175]
	assert updated_plane is plane
	assert updated_plane.callsign == "UPDATED"
	assert updated_plane.category == ADSB_Category.MEDIUM2
	assert updated_plane.last_update is not None
	assert updated_plane.last_update.tm_year > 1970
