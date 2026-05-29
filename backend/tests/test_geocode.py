"""
Unit tests for geocode_place tool.
Network-dependent tests are marked with @pytest.mark.network.
Run offline tests only: pytest -m "not network"
"""
import pytest
from app.tools.geocode import geocode_place


class TestGeocodePlace:

    @pytest.mark.network
    def test_mumbai_india(self):
        result = geocode_place.invoke({"place": "Mumbai, India"})
        assert "error" not in result
        assert 18.0 < result["latitude"] < 20.0
        assert 72.0 < result["longitude"] < 74.0
        assert result["timezone"] == "Asia/Kolkata"

    @pytest.mark.network
    def test_new_york_usa(self):
        result = geocode_place.invoke({"place": "New York, USA"})
        assert "error" not in result
        assert 40.0 < result["latitude"] < 41.5
        assert -75.0 < result["longitude"] < -73.0
        assert result["timezone"] == "America/New_York"

    @pytest.mark.network
    def test_london_uk(self):
        result = geocode_place.invoke({"place": "London, UK"})
        assert "error" not in result
        assert 51.0 < result["latitude"] < 52.0
        assert result["timezone"] == "Europe/London"

    @pytest.mark.network
    def test_sydney_australia(self):
        result = geocode_place.invoke({"place": "Sydney, Australia"})
        assert "error" not in result
        assert result["timezone"] == "Australia/Sydney"

    @pytest.mark.network
    def test_reykjavik_iceland(self):
        result = geocode_place.invoke({"place": "Reykjavik, Iceland"})
        assert "error" not in result
        assert 63.0 < result["latitude"] < 65.0
        assert result["timezone"] == "Atlantic/Reykjavik"

    @pytest.mark.network
    def test_nonexistent_place_returns_error(self):
        result = geocode_place.invoke({"place": "Xyzzytown Nowhere Fake"})
        assert "error" in result
        assert "Xyzzytown" in result["error"] or "find" in result["error"].lower()

    # ── Offline validation tests ───────────────────────────────

    def test_empty_place_returns_error(self):
        result = geocode_place.invoke({"place": ""})
        assert "error" in result
        assert "empty" in result["error"].lower()

    def test_whitespace_only_returns_error(self):
        result = geocode_place.invoke({"place": "   "})
        assert "error" in result

    def test_too_long_place_returns_error(self):
        result = geocode_place.invoke({"place": "x" * 201})
        assert "error" in result
        assert "long" in result["error"].lower()

    def test_result_has_required_keys(self):
        """Smoke test structure — uses network but validates schema."""
        pytest.importorskip("geopy")  # skip if geopy not installed
        result = geocode_place.invoke({"place": "Paris, France"})
        if "error" not in result:
            assert "latitude" in result
            assert "longitude" in result
            assert "timezone" in result
            assert "display_name" in result
            assert isinstance(result["latitude"], float)
            assert isinstance(result["longitude"], float)
