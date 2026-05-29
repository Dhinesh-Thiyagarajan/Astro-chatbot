"""
Unit tests for compute_birth_chart tool.
All tests run offline — no API key required.
"""
import pytest
from app.tools.birth_chart import compute_birth_chart, _degree_to_sign, _find_house


# ── _degree_to_sign ────────────────────────────────────────────────────────────

class TestDegreeToSign:
    @pytest.mark.parametrize("longitude,expected_sign,expected_max_deg", [
        (0.0,   "Aries",       30.0),
        (15.0,  "Aries",       30.0),
        (29.99, "Aries",       30.0),
        (30.0,  "Taurus",      30.0),
        (60.0,  "Gemini",      30.0),
        (90.0,  "Cancer",      30.0),
        (120.0, "Leo",         30.0),
        (150.0, "Virgo",       30.0),
        (180.0, "Libra",       30.0),
        (210.0, "Scorpio",     30.0),
        (240.0, "Sagittarius", 30.0),
        (270.0, "Capricorn",   30.0),
        (300.0, "Aquarius",    30.0),
        (330.0, "Pisces",      30.0),
        (359.9, "Pisces",      30.0),
        (360.0, "Aries",       30.0),   # wraps
        (720.0, "Aries",       30.0),   # double wrap
    ])
    def test_sign_boundaries(self, longitude, expected_sign, expected_max_deg):
        sign, deg = _degree_to_sign(longitude)
        assert sign == expected_sign, f"lon={longitude}: expected {expected_sign}, got {sign}"
        assert 0.0 <= deg < expected_max_deg, f"degree {deg} out of range for {sign}"

    def test_degree_within_sign_is_correct(self):
        sign, deg = _degree_to_sign(45.5)   # 15.5° into Taurus
        assert sign == "Taurus"
        assert abs(deg - 15.5) < 0.001


# ── compute_birth_chart ────────────────────────────────────────────────────────

class TestComputeBirthChart:
    """Known reference values verified against astro.com."""

    def test_aries_sun_new_york(self):
        result = compute_birth_chart.invoke({
            "date": "1990-04-10", "time": "12:00",
            "latitude": 40.7128, "longitude": -74.0060,
            "timezone": "America/New_York",
        })
        assert "error" not in result
        sun = result["planets"]["Sun"]
        assert sun["sign"] == "Aries"
        assert abs(sun["degree"] - 20.5) < 1.0
        assert sun["retrograde"] is False
        assert sun["house"] in range(1, 13)

    def test_scorpio_sun_los_angeles(self):
        result = compute_birth_chart.invoke({
            "date": "1988-11-05", "time": "08:00",
            "latitude": 34.0522, "longitude": -118.2437,
            "timezone": "America/Los_Angeles",
        })
        assert "error" not in result
        assert result["planets"]["Sun"]["sign"] == "Scorpio"
        assert abs(result["planets"]["Sun"]["degree"] - 13.0) < 1.5

    def test_capricorn_sun_sydney(self):
        result = compute_birth_chart.invoke({
            "date": "1992-01-10", "time": "15:30",
            "latitude": -33.8688, "longitude": 151.2093,
            "timezone": "Australia/Sydney",
        })
        assert "error" not in result
        assert result["planets"]["Sun"]["sign"] == "Capricorn"

    def test_all_ten_planets_present(self):
        result = compute_birth_chart.invoke({
            "date": "1985-06-15", "time": "10:00",
            "latitude": 51.5074, "longitude": -0.1278,
            "timezone": "Europe/London",
        })
        assert "error" not in result
        expected_planets = {"Sun", "Moon", "Mercury", "Venus", "Mars",
                            "Jupiter", "Saturn", "Uranus", "Neptune", "Pluto"}
        assert expected_planets == set(result["planets"].keys())

    def test_all_twelve_houses_present(self):
        result = compute_birth_chart.invoke({
            "date": "1985-06-15", "time": "10:00",
            "latitude": 51.5074, "longitude": -0.1278,
            "timezone": "Europe/London",
        })
        assert "error" not in result
        assert set(result["houses"].keys()) == {str(i) for i in range(1, 13)}

    def test_ascendant_and_midheaven_present(self):
        result = compute_birth_chart.invoke({
            "date": "1990-04-10", "time": "12:00",
            "latitude": 40.7128, "longitude": -74.0060,
            "timezone": "America/New_York",
        })
        assert "ascendant" in result
        assert "midheaven" in result
        assert "°" in result["ascendant"]
        assert "°" in result["midheaven"]

    def test_planet_house_assignment_valid(self):
        result = compute_birth_chart.invoke({
            "date": "1990-04-10", "time": "12:00",
            "latitude": 40.7128, "longitude": -74.0060,
            "timezone": "America/New_York",
        })
        assert "error" not in result
        for planet, data in result["planets"].items():
            assert "house" in data, f"{planet} missing house"
            assert 1 <= data["house"] <= 12, f"{planet} house {data['house']} out of range"

    # ── Error cases ────────────────────────────────────────────

    def test_future_date_rejected(self):
        result = compute_birth_chart.invoke({
            "date": "2030-01-01", "time": "12:00",
            "latitude": 40.7128, "longitude": -74.0060,
            "timezone": "America/New_York",
        })
        assert "error" in result
        assert "2030" in result["error"]

    def test_invalid_date_format(self):
        result = compute_birth_chart.invoke({
            "date": "not-a-date", "time": "12:00",
            "latitude": 40.7128, "longitude": -74.0060,
            "timezone": "America/New_York",
        })
        assert "error" in result

    def test_invalid_time_format(self):
        result = compute_birth_chart.invoke({
            "date": "1990-04-10", "time": "25:99",
            "latitude": 40.7128, "longitude": -74.0060,
            "timezone": "America/New_York",
        })
        assert "error" in result

    def test_latitude_out_of_range(self):
        result = compute_birth_chart.invoke({
            "date": "1990-04-10", "time": "12:00",
            "latitude": 999.0, "longitude": -74.0060,
            "timezone": "America/New_York",
        })
        assert "error" in result

    def test_longitude_out_of_range(self):
        result = compute_birth_chart.invoke({
            "date": "1990-04-10", "time": "12:00",
            "latitude": 40.7128, "longitude": 999.0,
            "timezone": "America/New_York",
        })
        assert "error" in result

    def test_unknown_timezone_rejected(self):
        result = compute_birth_chart.invoke({
            "date": "1990-04-10", "time": "12:00",
            "latitude": 40.7128, "longitude": -74.0060,
            "timezone": "Fake/Timezone",
        })
        assert "error" in result

    def test_southern_hemisphere(self):
        """Buenos Aires — southern hemisphere, negative latitude."""
        result = compute_birth_chart.invoke({
            "date": "1995-03-20", "time": "08:00",
            "latitude": -34.6037, "longitude": -58.3816,
            "timezone": "America/Argentina/Buenos_Aires",
        })
        assert "error" not in result
        assert result["planets"]["Sun"]["sign"] == "Pisces"

    def test_retrograde_flag_is_boolean(self):
        result = compute_birth_chart.invoke({
            "date": "1990-04-10", "time": "12:00",
            "latitude": 40.7128, "longitude": -74.0060,
            "timezone": "America/New_York",
        })
        assert "error" not in result
        for planet, data in result["planets"].items():
            assert isinstance(data["retrograde"], bool), f"{planet}.retrograde is not bool"

    def test_julian_day_returned(self):
        result = compute_birth_chart.invoke({
            "date": "1990-04-10", "time": "12:00",
            "latitude": 40.7128, "longitude": -74.0060,
            "timezone": "America/New_York",
        })
        assert "julian_day" in result
        # JD for 1990 should be around 2448000
        assert 2440000 < result["julian_day"] < 2460000
