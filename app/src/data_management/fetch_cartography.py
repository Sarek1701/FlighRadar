from pathlib import Path
import json
import requests # pyright: ignore[reportMissingModuleSource]
from typing import Any

def raw_to_geo(input_data: dict[str, Any] | None = None, input_path: Path | None = None, output_path: Path | None = None):
    def is_closed(coords: list[list[float]]):
        return coords[0] == coords[-1]

    if input_data is None:
        if input_path is None:
            raise ValueError("raw_to_geo requires either input_data or input_path")
        with open(input_path, encoding="utf-8") as f:
            osm = json.load(f)
    else:
        osm = input_data

    osm: dict[str, Any]
    features: list[dict[str, Any]] = []

    for element in osm["elements"]:

        tags = element.get("tags", {})

        # -------------------------
        # WAY
        # -------------------------

        if element["type"] == "way":

            if "geometry" not in element:
                continue

            coords: list[list[float]] = [

                [p["lon"], p["lat"]]

                for p in element["geometry"]
            ]

            aeroway = tags.get("aeroway")

            if aeroway == "apron" and is_closed(coords):

                geometry: dict[str, str|list[list[float]]| list[list[list[float]]]] = {

                    "type": "Polygon",

                    "coordinates": [coords]
                }

            else:

                geometry = {

                    "type": "LineString",

                    "coordinates": coords
                }

        # -------------------------
        # NODE
        # -------------------------

        elif element["type"] == "node":

            geometry = {

                "type": "Point",

                "coordinates": [

                    element["lon"],
                    element["lat"]
                ]
            }

        # -------------------------
        # RELATION
        # -------------------------

        elif element["type"] == "relation":

            if "bounds" not in element:
                continue

            bounds = element["bounds"]

            lon = (
                bounds["minlon"]
                + bounds["maxlon"]
            ) / 2

            lat = (
                bounds["minlat"]
                + bounds["maxlat"]
            ) / 2

            geometry = {

                "type": "Point",

                "coordinates": [
                    lon,
                    lat
                ]
            }

        else:
            continue

        feature = { # type: ignore

            "type": "Feature",

            "properties": {

                "id": element["id"],

                **tags
            },

            "geometry": geometry
        }

        features.append(feature) # type: ignore
    geojson = {"type": "FeatureCollection", "features": features}  # type: ignore

    if output_path is None:
        raise ValueError("raw_to_geo requires output_path")

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(geojson, f, ensure_ascii=False)

    print(f"{len(features)} features exportées vers {output_path}")



BREST_LAT = 48.390
BREST_LON = -4.486
RADIUS_M = 277800  # 150 NM

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT.parent / "web" / "static" / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

OVERPASS_URL = "https://overpass-api.de/api/interpreter"

query = f"""
[out:json][timeout:180];

(
  way["aeroway"="runway"](around:{RADIUS_M},{BREST_LAT},{BREST_LON});
  way["aeroway"="taxiway"](around:{RADIUS_M},{BREST_LAT},{BREST_LON});
  way["aeroway"="apron"](around:{RADIUS_M},{BREST_LAT},{BREST_LON});
  relation["aeroway"="aerodrome"](around:{RADIUS_M},{BREST_LAT},{BREST_LON});
  way["aeroway"="aerodrome"](around:{RADIUS_M},{BREST_LAT},{BREST_LON});
  node["aeroway"="aerodrome"](around:{RADIUS_M},{BREST_LAT},{BREST_LON});
);

out geom;
"""

print("Téléchargement données aéroportuaires OSM...")
response = requests.post(
    OVERPASS_URL,
    data={"data": query},
    headers={
        "Accept": "application/json",
        "User-Agent": "FlightRadar/1.0 (+https://github.com)"
    },
    timeout=300,
)
response.raise_for_status()

osm_json = response.json()

airports_geojson_path = DATA_DIR / "airports.geojson"
raw_to_geo(input_data=osm_json, output_path=airports_geojson_path)

land_geojson_path = DATA_DIR / "land.geojson"
NATURAL_EARTH_LAND_URL = (
    "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_land.geojson"
)

print()
print("Téléchargement de la couche de terre depuis Natural Earth...")
try:
    land_response = requests.get(
        NATURAL_EARTH_LAND_URL,
        headers={
            "Accept": "application/json",
            "User-Agent": "FlightRadar/1.0 (+https://github.com)"
        },
        timeout=300,
    )
    land_response.raise_for_status()
    land_geojson_path.write_text(land_response.text, encoding="utf-8")
    print(f"Land GeoJSON téléchargé et sauvegardé dans {land_geojson_path}")
except requests.RequestException as exc:
    print(f"Impossible de télécharger land.geojson depuis Natural Earth: {exc}")
    if not land_geojson_path.exists():
        with open(land_geojson_path, "w", encoding="utf-8") as f:
            json.dump({"type": "FeatureCollection", "features": []}, f, ensure_ascii=False)
        print(f"Création d'un fichier GeoJSON vide de secours : {land_geojson_path}")

print()
print("=== FIN ===")
print("Les données aéroportuaires sont dans :", airports_geojson_path)
print("Les données de terre sont dans :", land_geojson_path)
