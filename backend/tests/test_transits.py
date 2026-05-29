"""
Unit tests for get_daily_transits tool.
All tests run offline — no API key required.
"""
import pytest
from app.tools.transits import get_daily_transits, _angle_diff, _find_aspects

# Sample natal planets for aspect tests
SAMPLE_NATAL = {
    "Sun":     {"longitude": 20.52,  "sign": "Aries",   "degree": 20.52},
    "Moon":    {"longitude": 145.3,  "sign": "Leo",     "degree": 25.3},
    "Mercury": {"longitude": 5.1,    "sign": "Aries",   "degree": 5.1},
    "Venus":   {"longitude": 350.0,  "sign": "Pisces",  "degree": 20.0},
    "Mars":    {"longitude": 310.5,  "sign": "Aquarius","degree": 10.5},
}


class TestAngleDiff:
    @pytest.mark.parametrize("a,b,expected", [
        (0,   0,   0),
        (0,   180, 180),
        (180, 0,   180),
        (10,  350, 20),    # short path across 0°
        (350, 10,  20),
        (90,  270, 180),
        (45,  135, 90),
    ])
    def test_angle_diff(self, a, b, expected):
        result = _angle_diff(a, b)
        assert abs(result - expected) < 0.01, f"_angle_diff({a},{b}) = {result}, expected {expected}"


class TestGetDailyTransits:

    def test_basic_transit_structure(self):
        result = get_daily_transits.invoke({
            "query_date": "2026-05-29",
            "natal_planets": None,
        })
        assert "error" not in result
        assert result["date"] == "2026-05-29"
        assert "transiting_planets" in result
        assert "aspects_to_natal" not in result  # no natal provided

    def test_all_ten_planets_in_transits(self):
        result = get_daily_transits.invoke({
            "query_date": "2026-05-29",
            "natal_planets": None,
        })
        assert "error" not in result
        expected = {"Sun", "Moon", "Mercury", "Venus", "Mars",
                    "Jupiter", "Saturn", "Uranus", "Neptune", "Pluto"}
        assert expected == set(result["transiting_planets"].keys())

    def test_transit_planet_has_required_fields(self):
        result = get_daily_transits.invoke({
            "query_date": "2026-05-29",
            "natal_planets": None,
        })
        assert "error" not in result
        for planet, data in result["transiting_planets"].items():
            assert "sign" in data,      f"{planet} missing sign"
            assert "degree" in data,    f"{planet} missing degree"
            assert "longitude" in data, f"{planet} missing longitude"
            assert "retrograde" in data,f"{planet} missing retrograde"
            assert isinstance(data["retrograde"], bool)
            assert 0 <= data["longitude"] < 360

    def test_aspects_computed_when_natal_provided(self):
        result = get_daily_transits.invoke({
            "query_date": "2026-05-29",
            "natal_planets": SAMPLE_NATAL,
        })
        assert "error" not in result
        assert "aspects_to_natal" in result
        assert "aspect_count" in result
        assert isinstance(result["aspects_to_natal"], list)

    def test_aspect_structure(self):
        result = get_daily_transits.invoke({
            "query_date": "2026-05-29",
            "natal_planets": SAMPLE_NATAL,
        })
        assert "error" not in result
        for aspect in result["aspects_to_natal"]:
            assert "transiting_planet" in aspect
            assert "natal_planet" in aspect
            assert "aspect" in aspect
            assert "orb" in aspect
            assert aspect["aspect"] in {
                "Conjunction", "Sextile", "Square", "Trine", "Opposition"
            }
            assert 0 <= aspect["orb"] <= 8

    def test_invalid_date_format(self):
        result = get_daily_transits.invoke({
            "query_date": "not-a-date",
            "natal_planets": None,
        })
        assert "error" in result

    def test_future_date_out_of_range(self):
        result = get_daily_transits.invoke({
            "query_date": "2200-01-01",
            "natal_planets": None,
        })
        assert "error" in result

    def test_historical_date(self):
        """Transits should work for historical dates within range."""
        result = get_daily_transits.invoke({
            "query_date": "1990-04-10",
            "natal_planets": None,
        })
        assert "error" not in result
        assert result["transiting_planets"]["Sun"]["sign"] == "Aries"

    def test_sun_in_gemini_in_june(self):
        """Sun should be in Gemini in early June."""
        result = get_daily_transits.invoke({
            "query_date": "2025-06-10",
            "natal_planets": None,
        })
        assert "error" not in result
        assert result["transiting_planets"]["Sun"]["sign"] == "Gemini"
