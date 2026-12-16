"""Human-readable names for station keys used in figure titles and labels.

"Porto" alone is never used: it is ambiguous with Porto (Portugal), so the port station is
always "Porto de Vigo".
"""
from __future__ import annotations

NAMES = {
    "porto_vigo": "Porto de Vigo",
    "illas_cies": "Illas Cíes",
    "illa_ons": "Illa de Ons",
    "forcarei": "Forcarei",
    "campolongo": "Pontevedra-Campolongo",
}
SCHEDULES = {"weekday": "Sunday–Wednesday", "weekend": "Thursday–Saturday"}


def pretty(label: str) -> str:
    """'porto_vigo-forcarei' -> 'Porto de Vigo − Forcarei'."""
    return " − ".join(NAMES.get(p, p) for p in label.split("-"))


def season(s: str) -> str:
    """'2023_2024' -> '2023–24'."""
    a, b = s.split("_")
    return f"{a}–{b[-2:]}"
