# ADS-B Structs Summary

This document summarizes the classes defined in `src/ADSB/ADSB_struct.py`, the ADS-B message data they decode, and the key attributes exposed by each class.

## Overview
The module defines classes for ADS-B message payloads and a complete ADS-B frame:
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

The `ADSB_message` class inspects the message type code and constructs the appropriate specialized decoder. `ADSB_frame` wraps a full 14-byte Mode S frame and validates its CRC.

## Class Summaries

### `ADSB_AIRCRAFT_IDENTIFICATION`
Decodes the aircraft identification message content.

Attributes:
- `message`: raw 7-byte message payload
- `__type_code`: decoded ADS-B type code
- `__CA`: capability code
- `category`: `ADSB_Category` enum describing aircraft category
- `callsign`: decoded aircraft callsign string

---

### `ADSB_POSITION`
Base class for CPR-based position messages.

Attributes:
- `message`: raw message payload
- `_type_code`: internal/protected decoded ADS-B type code (single underscore indicates non-public use)
- `time`: odd/even frame flag
- `_cpr_format`: `ADSB_CPRFormat` enum
- `_cpr_latitude`: encoded CPR latitude field
- `_cpr_longitude`: encoded CPR longitude field
- `latitude`: decoded latitude (populated by `compute_position`)
- `longitude`: decoded longitude (populated by `compute_position`)

Methods:
- `compute_position(reference_position, surface=False)`: computes geographic position from CPR values and a reference position.

---

### `ADSB_AIRBORNE_POSITION`
Decodes airborne position information and extends `ADSB_POSITION`.

Attributes:
- `altitude_reference`: `ADSB_AltitudeReference` enum (`BAROMETRIC` or `GNSS`)
- `surveillance_status`: `ADSB_PositionSurveillanceStatus` enum
- `single_antenna`: boolean flag for single antenna use
- `_raw_altitude`: encoded altitude bits
- `altitude`: decoded altitude value
- `latitude`, `longitude`: inherited from `ADSB_POSITION`

Methods:
- `compute_altitude()`: decodes `raw_altitude` using the selected altitude reference.

---

### `ADSB_SURFACE_POSITION`
Decodes surface position information and extends `ADSB_POSITION`.

Attributes:
- `ground_track_valid`: boolean indicating validity of ground track
- `ground_track`: heading in degrees
- `ground_speed_type`: `ADSB_GroundSpeedType` enum indicating validity or reserved state
- `ground_speed`: speed in knots
- `latitude`, `longitude`: inherited from `ADSB_POSITION`

---

### `ADSB_AIRBORNE_VELOCITY`
Decodes airborne velocity messages.

Attributes:
- `message`: raw message payload
- `type_code`: decoded ADS-B type code
- `subtype`: velocity subtype
- `intent_change`: intent change indicator
- `ifr_capable`: IFR capability flag
- `navigation_uncertainty_category`: numeric uncertainty category
- `ground_speed`: computed ground speed (subtypes 1/2)
- `course_over_ground`: computed heading over ground (subtypes 1/2)
- `magnetic_heading`: magnetic heading (subtypes 3/4)
- `air_speed`: airspeed value (subtypes 3/4)
- `magnetic_heading_available`: boolean flag
- `air_speed_type`: `ADSB_AirspeedType` enum
- `vertical_rate_source`: `ADSB_VrSource` enum
- `vertical_speed`: vertical speed in feet per minute
- `gnss_baro_diff`: GNSS/Baro altitude difference
- `gnss_baro_diff_available`: boolean flag

---

### `ADSB_AIRCRAFT_OPERATION_STATUS`
Decodes aircraft operational status messages.

Attributes:
- `message`: raw message payload
- `type_code`: decoded ADS-B type code
- `subtype`: `ADSB_OpStatusType` enum (`AIRBORNE` or `SURFACE`)
- `airborne_capacity`: `ADSB_AirborneCapacity` enum (airborne subtype)
- `surface_capacity`: `ADSB_SurfaceCapacity` enum (surface subtype)
- `length_width_code`: `ADSB_LengthWidthCode` enum (surface subtype)
- `airborne_om`: `ADSB_AirborneOperationalMode` enum (airborne subtype)
- `surface_om`: `ADSB_SurfaceOperationalMode` enum (surface subtype)
- `version_number`: version number
- `NICs`: NIC-S indicator for version 1
- `NICa`: NIC-A indicator for version 2
- `NACp`: navigation accuracy category for position
- `gva`: geometric vertical accuracy (airborne subtype)
- `sil`: source integrity level
- `baro_integrity`: barometric integrity flag (airborne subtype)
- `track_angle_heading`: `ADSB_TrackAngleHeading` enum (surface subtype)
- `horizontal_reference`: `ADSB_HorizontalReference` enum
- `SILSupp`: supplemental SIL indicator for version 2

---

### `ADSB_AIRCRAFT_STATUS`
Decodes aircraft status messages.

Attributes:
- `message`: raw message payload
- `type_code`: decoded ADS-B type code
- `subtype`: `ADSB_AircraftStatusType` enum (`EMERGENCY` or `TCAS_RA`)
- `emergency_state`: `ADSB_EmergencyState` enum (emergency subtype)
- `squawk`: four-digit squawk code string (emergency subtype)
- `tcas`: raw TCAS RA payload bytes (TCAS_RA subtype)

---

### `ADSB_TARGET_STATE_AND_STATUS`
Decodes target state and status messages.

Attributes:
- `message`: raw message payload
- `type_code`: decoded ADS-B type code
- `subtype`: target state subtype
- `SILSupp`: supplemental SIL flag
- `fcu_altitude`: FCU altitude in feet or `None`
- `fms_altitude`: FMS altitude in feet or `None`
- `pressure_setting`: pressure setting in hPa or `None`
- `selected_heading_valid`: boolean indicator
- `selected_heading`: selected heading in degrees or `None`
- `NACp`: navigation accuracy category for position
- `NICb`: NIC-B barometric integrity indicator
- `sil`: source integrity level
- `auto_modes`: `ADSB_TargetStateAndStatusModes` enum flags
- `auto_modes_valid`: boolean indicating whether FCU mode bit is valid

---

### `ADSB_message`
Wraps raw ADS-B message payloads and dispatches decoding.

Attributes:
- `message`: raw 7-byte message payload
- `type_code`: decoded ADS-B type code
- `data`: decoded object for the message type or raw payload for reserved types
- `type_code_reduced`: `ADSB_typeCodeReduced` enum grouping the message class

Behavior:
- Selects the correct message decoder based on `type_code`.
- Uses `ADSB_AIRBORNE_POSITION`, `ADSB_SURFACE_POSITION`, `ADSB_AIRBORNE_VELOCITY`, `ADSB_AIRCRAFT_OPERATION_STATUS`, `ADSB_AIRCRAFT_STATUS`, or `ADSB_TARGET_STATE_AND_STATUS`.

---

### `ADSB_frame`
Represents a full ADS-B Mode S frame and validates CRC.

Attributes:
- `frame`: full 14-byte frame bytes
- `DF`: downlink format
- `CA`: `ADSB_Capability` enum
- `ICAO`: aircraft address as integer
- `raw_message`: raw 7-byte ME field extracted from the frame
- `message`: decoded `ADSB_message` object
- `valid`: boolean indicating whether CRC matches

Methods:
- `compute_crc()`: computes the 24-bit CRC for the frame using the ADS-B polynomial.

---

## Usage Notes
- `ADSB_frame` expects exactly 14 bytes and will raise `ValueError` otherwise.
- `ADSB_message` returns specialized objects for supported ADS-B type codes.
- Position decoding in `ADSB_POSITION` and subclasses requires a `reference_position` for CPR decoding.
- `ADSB_AIRBORNE_POSITION` and `ADSB_SURFACE_POSITION` compute latitude/longitude in `__init__`.
- Reserved or unsupported type codes are stored as raw bytes in `ADSB_message.data`.
