# ADS-B Structs Reference

This document provides an accurate reference for the classes in `src/ADSB/ADSB_struct.py`. It lists the public, protected (single-underscore) and private/name-mangled (double-underscore) attributes with their Python types and short descriptions.

Notes on underscores
- Attributes starting with `__` (double underscore) are name-mangled by Python and are class-private.
- Attributes starting with `_` (single underscore) are considered non-public / protected by convention.

## Overview
Classes:
- `ADSB_AIRCRAFT_IDENTIFICATION`
- `ADSB_POSITION` (base class)
- `ADSB_AIRBORNE_POSITION`
- `ADSB_SURFACE_POSITION`
- `ADSB_AIRBORNE_VELOCITY`
- `ADSB_AIRCRAFT_OPERATION_STATUS`
- `ADSB_AIRCRAFT_STATUS`
- `ADSB_TARGET_STATE_AND_STATUS`
- `ADSB_message`
- `ADSB_frame`

---

## `ADSB_AIRCRAFT_IDENTIFICATION`
Decodes aircraft identification messages.

Attributes:
- `message`: `bytes` — raw 7-byte message payload
- `_type_code`: `ADSB_typeCode` — decoded ADS-B type code (double-underscore, name-mangled)
- `_CA`: `int` — capability code extracted from the message (double-underscore, name-mangled)
- `category`: `ADSB_Category` — aircraft category enum
- `callsign`: `str` — decoded aircraft callsign

---

## `ADSB_POSITION`
Base class for CPR (Compact Position Reporting) position messages.

Attributes:
- `message`: `bytes` — raw 7-byte message payload
- `_type_code`: `ADSB_typeCode` (protected) — decoded ADS-B type code (single underscore, non-public)
- `time`: `bool` — odd/even frame flag used for CPR timestamp parity
- `cpr_format`: `ADSB_CPRFormat` — CPR format enum (odd/even)
- `cpr_latitude`: `int` — encoded CPR latitude value (integer bits)
- `cpr_longitude`: `int` — encoded CPR longitude value (integer bits)
- `latitude`: `float` — decoded geographic latitude (populated by `compute_position`)
- `longitude`: `float` — decoded geographic longitude (populated by `compute_position`)

Methods:
- `compute_position(reference_position: tuple[float, float], surface: bool = False) -> None` — computes `latitude` and `longitude` from CPR fields using a reference position.

---

## `ADSB_AIRBORNE_POSITION`
Airborne position message (extends `ADSB_POSITION`).

Attributes:
- `altitude_reference`: `ADSB_AltitudeReference` — `BAROMETRIC` or `GNSS`
- `surveillance_status`: `ADSB_PositionSurveillanceStatus` — surveillance status enum
- `single_antenna`: `bool` — single antenna indicator
- `_raw_altitude`: `int` — encoded altitude bits from message
- `altitude`: `float` — decoded altitude (feet when BAROMETRIC; meters converted when GNSS)
- Inherited from `ADSB_POSITION`: `message`, `_type_code`, `time`, `cpr_format`, `cpr_latitude`, `cpr_longitude`, `latitude`, `longitude`

Methods:
- `compute_altitude() -> None` — decodes `raw_altitude` into `altitude` based on `altitude_reference`.

---

## `ADSB_SURFACE_POSITION`
Surface position message (extends `ADSB_POSITION`).

Attributes:
- `ground_track_valid`: `bool` — whether `ground_track` is valid
- `ground_track`: `float` — ground track in degrees
- `ground_speed_type`: `ADSB_GroundSpeedType` — enum describing ground speed validity/type
- `ground_speed`: `float` — ground speed in knots
- Inherited from `ADSB_POSITION`: `message`, `_type_code`, `time`, `cpr_format`, `cpr_latitude`, `cpr_longitude`, `latitude`, `longitude`

---

## `ADSB_AIRBORNE_VELOCITY`
Airborne velocity message decoder.

Attributes:
- `message`: `bytes` — raw 7-byte message payload
- `_type_code`: `ADSB_typeCode` — decoded message type code
- `subtype`: `int` — velocity subtype (1..4)
- `intent_change`: `bool` — intent change flag
- `ifr_capable`: `bool` — IFR capable flag
- `navigation_uncertainty_category`: `int` — numeric UNC category
- `ground_speed`: `float | None` — ground speed (for subtypes 1/2) or `None`
- `course_over_ground`: `float | None` — course (degrees) or `None`
- `magnetic_heading`: `float | None` — magnetic heading (for subtypes 3/4) or `None`
- `air_speed`: `float | None` — airspeed value (for subtypes 3/4) or `None`
- `magnetic_heading_available`: `bool` — whether `magnetic_heading` is present
- `air_speed_type`: `ADSB_AirspeedType` — airspeed type enum
- `vertical_rate_source`: `ADSB_VrSource` — vertical rate source enum
- `vertical_speed`: `int` — vertical speed (feet per minute, sign handled)
- `gnss_baro_diff`: `int` — GNSS/Baro altitude difference when available
- `gnss_baro_diff_available`: `bool` — whether `gnss_baro_diff` is available

---

## `ADSB_AIRCRAFT_OPERATION_STATUS`
Aircraft operational status decoder.

Attributes:
- `message`: `bytes` — raw payload
- `_type_code`: `ADSB_typeCode`
- `subtype`: `ADSB_OpStatusType` — `AIRBORNE` or `SURFACE`
- `airborne_capacity`: `ADSB_AirborneCapacity | None` — if airborne subtype
- `surface_capacity`: `ADSB_SurfaceCapacity | None` — if surface subtype
- `length_width_code`: `ADSB_LengthWidthCode | None` — surface-only
- `airborne_om`: `ADSB_AirborneOperationalMode | None` — airborne-only
- `surface_om`: `ADSB_SurfaceOperationalMode | None` — surface-only
- `version_number`: `int` — version number parsed from message
- `NICs`: `bool | None` — NIC-S indicator (version 1)
- `NICa`: `bool | None` — NIC-A indicator (version 2)
- `NACp`: `int` — navigation accuracy category for position
- `gva`: `int | None` — geometric vertical accuracy (airborne only)
- `sil`: `int` — source integrity level
- `baro_integrity`: `int | None` — barometric integrity (airborne only)
- `track_angle_heading`: `ADSB_TrackAngleHeading | None` — surface-only
- `horizontal_reference`: `ADSB_HorizontalReference`
- `SILSupp`: `int | None` — supplemental SIL (version 2)

---

## `ADSB_AIRCRAFT_STATUS`
Aircraft status message decoder.

Attributes:
- `message`: `bytes`
- `_type_code`: `ADSB_typeCode`
- `subtype`: `ADSB_AircraftStatusType` (`EMERGENCY` or `TCAS_RA`)
- `emergency_state`: `ADSB_EmergencyState | None` — emergency subtype
- `squawk`: `str | None` — four-digit squawk (emergency subtype)
- `tcas`: `bytes | None` — raw TCAS RA payload (TCAS_RA subtype)

---

## `ADSB_TARGET_STATE_AND_STATUS`
Target state & status decoder.

Attributes:
- `message`: `bytes`
- `_type_code`: `ADSB_typeCode`
- `subtype`: `int`
- `SILSupp`: `bool`
- `fcu_altitude`: `int | None` — FCU altitude in feet
- `fms_altitude`: `int | None` — FMS altitude in feet
- `pressure_setting`: `float | None` — pressure setting in hPa
- `selected_heading_valid`: `bool`
- `selected_heading`: `float | None` — selected heading degrees
- `NACp`: `int`
- `NICb`: `int`
- `sil`: `int`
- `auto_modes`: `ADSB_TargetStateAndStatusModes`
- `auto_modes_valid`: `bool`

---

## `ADSB_message`
Wraps the 7-byte ME payload and dispatches to the appropriate decoder.

Attributes:
- `message`: `bytes` — raw 7-byte ME payload
- `_type_code`: `ADSB_typeCode`
- `data`: `object | bytes` — decoded object for known types or raw payload for reserved types
- `type_code_reduced`: `ADSB_typeCodeReduced` — high-level grouping enum

Behavior:
- Chooses the correct decoder class by inspecting `type_code` and constructs it.

---

## `ADSB_frame`
Full Mode S frame wrapper (14 bytes) with CRC validation.

Attributes:
- `frame`: `bytes` — full 14-byte frame
- `DF`: `int` — downlink format (first 5 bits)
- `CA`: `ADSB_Capability` — capability enum
- `ICAO`: `int` — 24-bit ICAO address
- `raw_message`: `bytes` — extracted 7-byte ME field
- `message`: `ADSB_message` — decoded ME payload
- `valid`: `bool` — CRC check result

Methods:
- `compute_crc() -> int` — compute 24-bit CRC using ADS-B polynomial

---

If you want, I can also add brief examples showing how to instantiate each class and access typed attributes. Any further name changes to the code? I can keep the docs in sync.
