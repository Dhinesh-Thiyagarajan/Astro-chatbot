"""
Tool: get_daily_transits
Fetches current planetary positions for a given date and computes
aspects between transiting planets and the user's natal chart.
"""
from __future__ import annotations

import logging
from datetime import date, datetime
from typing import Any, Dict, List, Optional

import swisseph as swe
from langchain_core.tools import tool

from .birth_chart import PLANETS, SIGNS, _degree_to_sign, _julian_day

logger = logging.getLogger(__name__)

# Aspect definitions: name → (angle, orb)
ASPECTS = {
    "Conjunction": (0, 8),
    "Sextile": (60, 6),
    "Square": (90, 8),
    "Trine": (120, 8),
    "Opposition": (180, 8),
}


def _angle_diff(a: float, b: float) -> float:
    """Shortest angular distance between two ecliptic longitudes."""
    diff = abs(a - b) % 360
    return diff if diff <= 180 else 360 - diff


def _compute_transits_for_date(dt: datetime) -> Dict[str, Any]:
    """Compute planetary positions for a given UTC datetime."""
    jd = _julian_day(dt)
    result = {}
    for name, planet_id in PLANETS.items():
        try:
            pos, _ = swe.calc_ut(jd, planet_id, swe.FLG_SWIEPH | swe.FLG_SPEED)
            lon = pos[0]
            speed = pos[3]
            sign, deg = _degree_to_sign(lon)
            result[name] = {
                "longitude": round(lon, 4),
                "sign": sign,
                "degree": deg,
                "retrograde": speed < 0,
            }
        except Exception as e:
            logger.error("Transit error for %s: %s", name, e)
            result[name] = {"error": str(e)}
    return result


def _find_aspects(
    transiting: Dict[str, Any],
    natal: Dict[str, Any],
) -> List[Dict[str, Any]]:
    """Find aspects between transiting planets and natal planets."""
    aspects_found = []
    for t_name, t_data in transiting.items():
        if "error" in t_data:
            continue
        for n_name, n_data in natal.items():
            if "error" in n_data:
                continue
            diff = _angle_diff(t_data["longitude"], n_data["longitude"])
            for aspect_name, (angle, orb) in ASPECTS.items():
                if abs(diff - angle) <= orb:
                    aspects_found.append({
                        "transiting_planet": t_name,
                        "natal_planet": n_name,
                        "aspect": aspect_name,
                        "orb": round(abs(diff - angle), 2),
                        "applying": True,  # Simplified; full calc needs speed comparison
                    })
    return aspects_found


@tool
def get_daily_transits(
    query_date: str,
    natal_planets: Optional[dict] = None,
) -> dict:
    """
    Get current planetary transits for a given date, optionally compared to a natal chart.

    Args:
        query_date: Date in YYYY-MM-DD format to compute transits for.
        natal_planets: Optional dict of natal planet positions (from compute_birth_chart).
                       If provided, aspects between transits and natal chart are included.

    Returns:
        dict with keys: date, transiting_planets, aspects (if natal provided)
        or an error dict with key: error
    """
    try:
        dt = datetime.strptime(query_date, "%Y-%m-%d")
    except ValueError:
        return {"error": f"Invalid date format '{query_date}'. Expected YYYY-MM-DD."}

    if dt.year < 1800 or dt.year > 2100:
        return {"error": f"Date year {dt.year} is outside supported range (1800–2100)."}

    # Use noon UTC for daily transits
    dt = dt.replace(hour=12, minute=0, second=0)

    transiting = _compute_transits_for_date(dt)

    result: Dict[str, Any] = {
        "date": query_date,
        "transiting_planets": transiting,
    }

    if natal_planets:
        aspects = _find_aspects(transiting, natal_planets)
        result["aspects_to_natal"] = aspects
        result["aspect_count"] = len(aspects)

    return result
