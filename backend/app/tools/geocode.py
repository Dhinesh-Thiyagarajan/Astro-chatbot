"""
Tool: geocode_place
Resolves a place name to latitude, longitude, and IANA timezone.
Uses geopy (Nominatim) + timezonefinder — no paid API key required.
"""
from __future__ import annotations

import logging
from typing import Optional

from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut, GeocoderServiceError
from timezonefinder import TimezoneFinder
from langchain_core.tools import tool

logger = logging.getLogger(__name__)

_geocoder = Nominatim(user_agent="aradhana-astroagent/1.0")
_tf = TimezoneFinder()


@tool
def geocode_place(place: str) -> dict:
    """
    Resolve a place name to geographic coordinates and timezone.

    Args:
        place: Human-readable place name, e.g. "Mumbai, India" or "New York, USA"

    Returns:
        dict with keys: place, latitude, longitude, timezone, display_name
        or an error dict with key: error
    """
    if not place or not place.strip():
        return {"error": "Place name cannot be empty."}

    place = place.strip()
    if len(place) > 200:
        return {"error": "Place name is too long."}

    try:
        location = _geocoder.geocode(place, timeout=10, language="en")
    except GeocoderTimedOut:
        return {"error": "Geocoding service timed out. Please try again."}
    except GeocoderServiceError as e:
        logger.error("Geocoder service error: %s", e)
        return {"error": "Geocoding service unavailable."}

    if location is None:
        return {"error": f"Could not find coordinates for '{place}'. Try a more specific name."}

    lat, lon = location.latitude, location.longitude
    tz = _tf.timezone_at(lat=lat, lng=lon)

    if tz is None:
        # Fallback for edge cases (e.g. middle of ocean)
        tz = "UTC"
        logger.warning("No timezone found for %s (%f, %f), defaulting to UTC", place, lat, lon)

    return {
        "place": place,
        "display_name": location.address,
        "latitude": round(lat, 6),
        "longitude": round(lon, 6),
        "timezone": tz,
    }
