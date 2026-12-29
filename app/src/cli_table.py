"""Affichage en tableau des avions suivis par airplane_manager (pip install rich)."""
from calendar import timegm
from dataclasses import dataclass
from time import gmtime
from typing import Any, Callable
from planes.planes_struct import airplane
from ADSB.ADSB_constants import ADSB_EmergencyState

from rich import box
from rich.table import Table
from rich.text import Text


@dataclass
class Column:
    title: str
    priority: int                   # 1 = indispensable, plus grand = masqué en premier
    width: int
    value: Callable[[Any], Any]     # extrait la valeur d'un objet airplane
    fmt: str = "{}"
    justify: str = "right"


def age(plane) -> int:
    return timegm(gmtime()) - timegm(plane.last_update)


# Unités supposées : ft, kt, ft/min
COLUMNS = [
    Column("ICAO", 1, 6, lambda p: f"{p.ICAO:06X}", justify="left"),
    Column("Flight", 1, 8, lambda p: p.callsign, justify="left"),
    Column("Airline", 1, 12, lambda p: p.airline, justify="left"),
    Column("Alt ft", 1, 6, lambda p: p.altitude, "{:.0f}"),
    Column("GS kt", 2, 5, lambda p: p.ground_speed, "{:.0f}"),
    Column("Route", 3, 9, lambda p: p.course_over_ground, "{:03.0f}"),
    Column("V/S", 3, 6, lambda p: p.vertical_speed, "{:+.0f}"),
    Column("AP", 5, 4, lambda p: ("ON" if p.automodes.AUTOPILOT_ENGAGED else "OFF") if (p.automodes is not None and p.automodes.FCU_MODE_BIT ) else None),
    Column("Sqk", 2, 4, lambda p: p.squawk),
    Column("Lat", 4, 10, lambda p: p.position_text()[0]),
    Column("Lon", 4, 10, lambda p: p.position_text()[1]),
    Column("Age", 4, 6, age),
]


def visible_columns(term_width: int) -> list[Column]:
    cols = list(COLUMNS)
    # largeur + 3 (marges et séparateur) par colonne
    while len(cols) > 1 and sum(c.width + 3 for c in cols) > term_width:
        cols.remove(max(reversed(cols), key=lambda c: c.priority))
    return cols


def cell(col: Column, plane) -> Text:
    v = col.value(plane)
    return Text("-" if v is None else col.fmt.format(v))


def build_table(manager, term_width: int, max_rows: int) -> Table:
    # copie : le feeder peut ajouter un avion pendant l'affichage
    planes = list(manager.airplanes.values())
    # urgences d'abord, puis tri par ICAO pour que les lignes ne sautent pas
    planes.sort(key=lambda p: ((p.emergency_state is not None and p.emergency_state != ADSB_EmergencyState.NO_EMERGENCY), -p.ICAO))

    cols = visible_columns(term_width)
    hidden = max(len(planes) - max_rows, 0)
    caption = f"{len(planes)} avion(s) suivis"
    if hidden:
        caption += f", {hidden} non affiché(s)"

    table = Table(box=box.SIMPLE_HEAD, pad_edge=False, caption=caption)
    for c in cols:
        table.add_column(c.title, justify=c.justify, width=c.width, no_wrap=True)
    for p in planes[:max_rows]:
        style = "bold white on red" if (p.emergency_state is not None and p.emergency_state != ADSB_EmergencyState.NO_EMERGENCY) else "dim" if age(p) > 30 else ""
        table.add_row(*(cell(c, p) for c in cols), style=style)
    return table