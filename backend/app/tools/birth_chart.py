"""
Tool: compute_birth_chart
Computes a natal chart using pyswisseph (Swiss Ephemeris).
Returns planetary positions (sign, degree, house, retrograde) and house cusps.
"""
from __future__ import annotations

import logging
import math
from datetime import datetime
from typing import Any, Dict, Optional
from zoneinfo import ZoneInfo

import swisseph as swe
from langchain_core.tools import tool

logger = logging.getLogger(__name__)

# Swiss Ephemeris planet IDs
PLANETS = {
    "Sun": swe.SUN,
    "Moon": swe.MOON,
    "Mercury": swe.MERCURY,
    "Venus": swe.VENUS,
    "Mars": swe.MARS,
    "Jupiter": swe.JUPITER,
    "Saturn": swe.SATURN,
    "Uranus": swe.URANUS,
    "Neptune": swe.NEPTUNE,
    "Pluto": swe.PLUTO,
}

SIGNS = [
    "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
    "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces",
]


def _degree_to_sign(degree: float) -> tuple[str, float]:
    """Convert ecliptic longitude to zodiac sign and degree within sign."""
    degree = degree % 360
    sign_index = int(degree / 30)
    degree_in_sign = degree - sign_index * 30
    return SIGNS[sign_index], round(degree_in_sign, 4)


def _julian_day(dt_utc: datetime) -> float:
    """Convert a UTC datetime to Julian Day Number."""
    return swe.julday(
        dt_utc.year,
        dt_utc.month,
        dt_utc.day,
        dt_utc.hour + dt_utc.minute / 60.0 + dt_utc.second / 3600.0,
    )


@tool
def compute_birth_chart(
    date: str,
    time: str,
    latitude: float,
    longitude: float,
    timezone: str,
) -> dict:
    """
    Compute a natal birth chart using the Swiss Ephemeris.

    Args:
        date: Birth date in YYYY-MM-DD format.
        time: Birth time in HH:MM (24h) format. Use "12:00" if unknown.
        latitude: Geographic latitude of birth place (decimal degrees).
        longitude: Geographic longitude of birth place (decimal degrees).
        timezone: IANA timezone string, e.g. "America/New_York".

    Returns:
        dict with keys: planets, houses, ascendant, midheaven, julian_day
        or an error dict with key: error
    """
    # --- Input validation ---
    try:
        birth_dt_local = datetime.strptime(f"{date} {time}", "%Y-%m-%d %H:%M")
    except ValueError:
        return {"error": f"Invalid date/time format. Expected YYYY-MM-DD and HH:MM, got '{date}' and '{time}'."}

    # Validate date range — must be in the past and within ephemeris coverage
    from datetime import date as _date
    current_year = _date.today().year
    if birth_dt_local.year < 1800 or birth_dt_local.year > current_year:
        return {"error": f"Birth year {birth_dt_local.year} is outside the supported range (1800–{current_year})."}

    if not (-90 <= latitude <= 90):
        return {"error": f"Latitude {latitude} is out of range (-90 to 90)."}
    if not (-180 <= longitude <= 180):
        return {"error": f"Longitude {longitude} is out of range (-180 to 180)."}

    try:
        tz = ZoneInfo(timezone)
    except Exception:
        return {"error": f"Unknown timezone '{timezone}'."}

    # Convert local time to UTC
    birth_dt_local = birth_dt_local.replace(tzinfo=tz)
    birth_dt_utc = birth_dt_local.astimezone(ZoneInfo("UTC"))

    jd = _julian_day(birth_dt_utc)

    # --- Compute planetary positions ---
    planets_result: Dict[str, Any] = {}
    for name, planet_id in PLANETS.items():
        try:
            pos, ret_flags = swe.calc_ut(jd, planet_id, swe.FLG_SWIEPH | swe.FLG_SPEED)
            lon = pos[0]
            speed = pos[3]  # degrees/day; negative = retrograde
            sign, deg_in_sign = _degree_to_sign(lon)
            planets_result[name] = {
                "longitude": round(lon, 4),
                "sign": sign,
                "degree": deg_in_sign,
                "retrograde": speed < 0,
            }
        except Exception as e:
            logger.error("Error computing %s: %s", name, e)
            planets_result[name] = {"error": str(e)}

    # --- Compute houses (Placidus system) ---
    try:
        cusps, ascmc = swe.houses(jd, latitude, longitude, b"P")  # P = Placidus
        houses_result: Dict[str, Any] = {}
        for i, cusp in enumerate(cusps, start=1):
            sign, deg = _degree_to_sign(cusp)
            houses_result[str(i)] = {
                "longitude": round(cusp, 4),
                "sign": sign,
                "degree": deg,
            }

        asc_lon = ascmc[0]
        mc_lon = ascmc[1]
        asc_sign, asc_deg = _degree_to_sign(asc_lon)
        mc_sign, mc_deg = _degree_to_sign(mc_lon)

        # Assign house numbers to planets
        cusp_lons = list(cusps)
        for name, pdata in planets_result.items():
            if "error" in pdata:
                continue
            plon = pdata["longitude"]
            house_num = _find_house(plon, cusp_lons)
            planets_result[name]["house"] = house_num

    except Exception as e:
        logger.error("Error computing houses: %s", e)
        return {"error": f"House computation failed: {e}"}

    return {
        "planets": planets_result,
        "houses": houses_result,
        "ascendant": f"{asc_sign} {asc_deg:.2f}°",
        "ascendant_longitude": round(asc_lon, 4),
        "midheaven": f"{mc_sign} {mc_deg:.2f}°",
        "midheaven_longitude": round(mc_lon, 4),
        "julian_day": round(jd, 6),
        "birth_utc": birth_dt_utc.isoformat(),
    }


def _find_house(planet_lon: float, cusps: list) -> int:
    """Determine which house a planet falls in given house cusp longitudes."""
    planet_lon = planet_lon % 360
    for i in range(12):
        cusp_start = cusps[i] % 360
        cusp_end = cusps[(i + 1) % 12] % 360
        if cusp_start <= cusp_end:
            if cusp_start <= planet_lon < cusp_end:
                return i + 1
        else:  # Wraps around 0°
            if planet_lon >= cusp_start or planet_lon < cusp_end:
                return i + 1
    return 1  # Fallback
