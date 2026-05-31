# Documentation des classes ADS-B

## `ADSB_AIRCRAFT_IDENTIFICATION`

Représente un message ADS-B d'identification d'aéronef (callsign et catégorie).

### Attributs

| Nom          | Type            | Description                                     |
| ------------ | --------------- | ----------------------------------------------- |
| `message`    | `bytes`         | Message ADS-B brut (champ ME).                  |
| `_type_code` | `ADSB_typeCode` | Type de message ADS-B.                          |
| `_CA`        | `int`           | Category / Capability bits extraits du message. |
| `category`   | `ADSB_Category` | Catégorie de l'aéronef.                         |
| `callsign`   | `str`           | Indicatif radio (callsign) décodé.              |

---

## `ADSB_POSITION`

Classe de base pour les messages contenant une position CPR.

### Attributs

| Nom              | Type             | Description                                        |
| ---------------- | ---------------- | -------------------------------------------------- |
| `message`        | `bytes`          | Message ADS-B brut.                                |
| `_type_code`     | `ADSB_typeCode`  | Type de message.                                   |
| `time`           | `bool`           | Indicateur de synchronisation temporelle CPR.      |
| `_cpr_format`    | `ADSB_CPRFormat` | Format CPR (even/odd).                             |
| `_cpr_latitude`  | `int`            | Latitude CPR encodée sur 17 bits.                  |
| `_cpr_longitude` | `int`            | Longitude CPR encodée sur 17 bits.                 |
| `latitude`       | `float`          | Latitude décodée (créée par `_compute_position`).  |
| `longitude`      | `float`          | Longitude décodée (créée par `_compute_position`). |

### Méthodes

#### `_compute_position(reference_position, surface=False) -> None`

Calcule la latitude et la longitude à partir des coordonnées CPR.

---

## `ADSB_AIRBORNE_POSITION`

Hérite de `ADSB_POSITION`.

Représente une position aérienne avec altitude.

### Attributs

| Nom                   | Type                              |      |
| --------------------- | --------------------------------- | ---- |
| `altitude_reference`  | `ADSB_AltitudeReference`          |      |
| `surveillance_status` | `ADSB_PositionSurveillanceStatus` |      |
| `single_antenna`      | `bool`                            |      |
| `_raw_altitude`       | `int`                             |      |
| `altitude`            | `float                            | int` |
| `latitude`            | `float`                           |      |
| `longitude`           | `float`                           |      |
| `time`                | `bool`                            |      |

### Méthodes

#### `_compute_altitude() -> None`

Calcule l'altitude réelle à partir de `_raw_altitude`.

---

## `ADSB_SURFACE_POSITION`

Hérite de `ADSB_POSITION`.

Représente une position au sol.

### Attributs

| Nom                  | Type                   |
| -------------------- | ---------------------- |
| `ground_track_valid` | `bool`                 |
| `ground_track`       | `float`                |
| `ground_speed_type`  | `ADSB_GroundSpeedType` |
| `ground_speed`       | `float`                |
| `latitude`           | `float`                |
| `longitude`          | `float`                |
| `time`               | `bool`                 |

---

## `ADSB_AIRBORNE_VELOCITY`

Représente un message de vitesse aérienne.

### Attributs

| Nom                          | Type                |
| ---------------------------- | ------------------- |
| `message`                    | `bytes`             |
| `_type_code`                 | `ADSB_typeCode`     |
| `subtype`                    | `int`               |
| `intent_change`              | `bool`              |
| `ifr_capable`                | `bool`              |
| `NUCr`                       | `int`               |
| `ground_speed`               | `float \| None`     |
| `course_over_ground`         | `float \| None`     |
| `magnetic_heading_available` | `bool`              |
| `magnetic_heading`           | `float \| None`     |
| `air_speed_type`             | `ADSB_AirspeedType` |
| `air_speed`                  | `float \| None`     |
| `vertical_rate_source`       | `ADSB_VrSource`     |
| `vertical_speed`             | `int`               |
| `gnss_baro_diff_available`   | `bool`              |
| `gnss_baro_diff`             | `int`               |

### Remarques

Selon le sous-type :

* Sous-types 1-2 : vitesse sol et route.
* Sous-types 3-4 : vitesse air et cap magnétique.

---

## `ADSB_AIRCRAFT_OPERATION_STATUS`

Représente un message « Aircraft Operational Status ».

### Attributs

| Nom                    | Type                                   |
| ---------------------- | -------------------------------------- |
| `message`              | `bytes`                                |
| `_type_code`           | `ADSB_typeCode`                        |
| `subtype`              | `ADSB_OpStatusType`                    |
| `airborne_capacity`    | `ADSB_AirborneCapacity \| None`        |
| `surface_capacity`     | `ADSB_SurfaceCapacity \| None`         |
| `length_width_code`    | `ADSB_LengthWidthCode \| None`         |
| `airborne_om`          | `ADSB_AirborneOperationalMode \| None` |
| `surface_om`           | `ADSB_SurfaceOperationalMode \| None`  |
| `version_number`       | `int`                                  |
| `NICs`                 | `bool \| None`                         |
| `NICa`                 | `bool \| None`                         |
| `NACp`                 | `int`                                  |
| `gva`                  | `int \| None`                          |
| `sil`                  | `int`                                  |
| `baro_integrity`       | `int \| None`                          |
| `track_angle_heading`  | `ADSB_TrackAngleHeading \| None`       |
| `horizontal_reference` | `ADSB_HorizontalReference`             |
| `SILSupp`              | `int \| None`                          |

---

## `ADSB_AIRCRAFT_STATUS`

Représente un message « Aircraft Status ».

### Attributs

| Nom               | Type                          |
| ----------------- | ----------------------------- |
| `message`         | `bytes`                       |
| `_type_code`      | `ADSB_typeCode`               |
| `subtype`         | `ADSB_AircraftStatusType`     |
| `emergency_state` | `ADSB_EmergencyState \| None` |
| `squawk`          | `str \| None`                 |
| `tcas`            | `bytes \| None`               |

### Remarques

#### Mode Emergency

* `emergency_state` renseigné.
* `squawk` renseigné.

#### Mode TCAS RA

* `tcas` contient les données brutes TCAS.
* `emergency_state` et `squawk` valent `None`.

---

## `ADSB_TARGET_STATE_AND_STATUS`

Représente un message « Target State and Status ».

### Attributs

| Nom                      | Type                             |
| ------------------------ | -------------------------------- |
| `message`                | `bytes`                          |
| `_type_code`             | `ADSB_typeCode`                  |
| `subtype`                | `int`                            |
| `SILSupp`                | `bool`                           |
| `fcu_altitude`           | `int \| None`                    |
| `fms_altitude`           | `int \| None`                    |
| `pressure_setting`       | `float \| None`                  |
| `selected_heading_valid` | `bool`                           |
| `selected_heading`       | `float \| None`                  |
| `NACp`                   | `int`                            |
| `NICb`                   | `int`                            |
| `sil`                    | `int`                            |
| `auto_modes`             | `ADSB_TargetStateAndStatusModes` |
| `auto_modes_valid`       | `bool`                           |

---

## `ADSB_RESERVED`

Classe générique pour les types de messages ADS-B non pris en charge.

### Attributs

| Nom          | Type            |
| ------------ | --------------- |
| `message`    | `bytes`         |
| `_type_code` | `ADSB_typeCode` |

---

## `ADSB_message`

Représente le champ ME complet et réalise le dispatch vers la classe appropriée.

### Attributs

| Nom                 | Type                                                                                                                                                                                                                   |
| ------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `message`           | `bytes`                                                                                                                                                                                                                |
| `type_code`         | `ADSB_typeCode`                                                                                                                                                                                                        |
| `type_code_reduced` | `ADSB_typeCodeReduced`                                                                                                                                                                                                 |
| `data`              | `ADSB_AIRCRAFT_IDENTIFICATION \| ADSB_AIRBORNE_POSITION \| ADSB_SURFACE_POSITION \| ADSB_AIRBORNE_VELOCITY \| ADSB_AIRCRAFT_OPERATION_STATUS \| ADSB_AIRCRAFT_STATUS \| ADSB_TARGET_STATE_AND_STATUS \| ADSB_RESERVED` |

### Rôle

Cette classe agit comme une fabrique (« factory ») de décodage ADS-B.

---

## `ADSB_frame`

Représente une trame ADS-B complète de 112 bits (14 octets).

### Attributs

| Nom           | Type              |
| ------------- | ----------------- |
| `frame`       | `bytes`           |
| `DF`          | `int`             |
| `CA`          | `ADSB_Capability` |
| `ICAO`        | `int`             |
| `raw_message` | `bytes`           |
| `message`     | `ADSB_message`    |
| `valid`       | `bool`            |

### Méthodes

#### `compute_crc() -> int`

Calcule le CRC ADS-B Mode-S sur les 11 premiers octets de la trame.

### Structure de la trame

| Champ   | Taille   |
| ------- | -------- |
| DF + CA | 1 octet  |
| ICAO    | 3 octets |
| ME      | 7 octets |
| CRC     | 3 octets |

Total : **14 octets (112 bits)**.
