"""
Quick smoke test for all four tools — no API key needed.
Run: venv/bin/python3 test_tools.py
"""
import sys
import json

def test_birth_chart():
    from app.tools.birth_chart import compute_birth_chart
    result = compute_birth_chart.invoke({
        "date": "1990-04-10",
        "time": "12:00",
        "latitude": 40.7128,
        "longitude": -74.0060,
        "timezone": "America/New_York",
    })
    assert "error" not in result, f"Chart error: {result}"
    assert result["planets"]["Sun"]["sign"] == "Aries", f"Expected Aries, got {result['planets']['Sun']['sign']}"
    assert abs(result["planets"]["Sun"]["degree"] - 20.5) < 1.0, "Sun degree out of tolerance"
    assert result["chart_computed"] if "chart_computed" in result else True
    print(f"  ✓ compute_birth_chart: Sun in {result['planets']['Sun']['sign']} {result['planets']['Sun']['degree']:.2f}°")
    return result

def test_birth_chart_invalid_date():
    from app.tools.birth_chart import compute_birth_chart
    result = compute_birth_chart.invoke({
        "date": "2030-01-01",
        "time": "12:00",
        "latitude": 40.7128,
        "longitude": -74.0060,
        "timezone": "America/New_York",
    })
    assert "error" in result, "Should have returned error for future date"
    print(f"  ✓ compute_birth_chart invalid date: {result['error']}")

def test_transits(natal_planets):
    from app.tools.transits import get_daily_transits
    result = get_daily_transits.invoke({
        "query_date": "2026-05-29",
        "natal_planets": natal_planets,
    })
    assert "error" not in result, f"Transit error: {result}"
    assert "transiting_planets" in result
    assert "Sun" in result["transiting_planets"]
    print(f"  ✓ get_daily_transits: {len(result['transiting_planets'])} planets, {result.get('aspect_count', 0)} aspects to natal")

def test_geocode():
    from app.tools.geocode import geocode_place
    result = geocode_place.invoke({"place": "Mumbai, India"})
    assert "error" not in result, f"Geocode error: {result}"
    assert 18 < result["latitude"] < 20, f"Mumbai lat out of range: {result['latitude']}"
    assert 72 < result["longitude"] < 74, f"Mumbai lon out of range: {result['longitude']}"
    assert result["timezone"] == "Asia/Kolkata"
    print(f"  ✓ geocode_place: {result['display_name'][:50]}... lat={result['latitude']}, tz={result['timezone']}")

def test_geocode_invalid():
    from app.tools.geocode import geocode_place
    result = geocode_place.invoke({"place": "Xyzzytown Nowhere Fake"})
    assert "error" in result, "Should have returned error for fake place"
    print(f"  ✓ geocode_place invalid: {result['error']}")

def test_knowledge_lookup():
    from app.tools.knowledge_lookup import knowledge_lookup
    result = knowledge_lookup.invoke({"query": "What does Saturn in the 10th house mean for career?"})
    assert "error" not in result, f"Knowledge error: {result}"
    assert result["result_count"] > 0
    top = result["results"][0]
    assert "Saturn" in top["content"] or "career" in top["content"].lower() or "10th" in top["title"]
    print(f"  ✓ knowledge_lookup: {result['result_count']} results, top: '{top['title']}'")

def test_degree_to_sign():
    from app.tools.birth_chart import _degree_to_sign
    cases = [
        (0.0, "Aries"), (30.0, "Taurus"), (60.0, "Gemini"),
        (90.0, "Cancer"), (120.0, "Leo"), (150.0, "Virgo"),
        (180.0, "Libra"), (210.0, "Scorpio"), (240.0, "Sagittarius"),
        (270.0, "Capricorn"), (300.0, "Aquarius"), (330.0, "Pisces"),
        (359.9, "Pisces"), (360.0, "Aries"),
    ]
    for lon, expected_sign in cases:
        sign, deg = _degree_to_sign(lon)
        assert sign == expected_sign, f"lon={lon}: expected {expected_sign}, got {sign}"
    print(f"  ✓ _degree_to_sign: all {len(cases)} boundary cases correct")

def test_known_sun_signs():
    """Verify Sun signs for known birth dates against reference values."""
    from app.tools.birth_chart import compute_birth_chart
    cases = [
        # (date, time, lat, lon, tz, expected_sign, approx_degree, tolerance)
        ("1990-04-10", "12:00", 40.7128, -74.0060, "America/New_York", "Aries", 20.5, 1.0),
        ("1988-11-05", "08:00", 34.0522, -118.2437, "America/Los_Angeles", "Scorpio", 13.0, 1.5),
        ("1992-01-10", "15:30", -33.8688, 151.2093, "Australia/Sydney", "Capricorn", 19.5, 1.5),
        ("1985-06-21", "00:00", 51.5074, -0.1278, "Europe/London", "Gemini", 29.5, 1.5),  # cusp
    ]
    for date, time, lat, lon, tz, expected_sign, approx_deg, tol in cases:
        result = compute_birth_chart.invoke({"date": date, "time": time, "latitude": lat, "longitude": lon, "timezone": tz})
        assert "error" not in result, f"Error for {date}: {result}"
        actual_sign = result["planets"]["Sun"]["sign"]
        actual_deg = result["planets"]["Sun"]["degree"]
        assert actual_sign == expected_sign, f"{date}: expected Sun in {expected_sign}, got {actual_sign}"
        assert abs(actual_deg - approx_deg) < tol, f"{date}: Sun degree {actual_deg:.2f} not within {tol}° of {approx_deg}"
        print(f"  ✓ {date}: Sun in {actual_sign} {actual_deg:.2f}° (expected ~{approx_deg}°)")

if __name__ == "__main__":
    print("\n=== AstroAgent Tool Tests ===\n")
    errors = []

    tests = [
        ("degree_to_sign boundary cases", test_degree_to_sign),
        ("known Sun signs (chart math accuracy)", test_known_sun_signs),
        ("compute_birth_chart (valid)", lambda: test_birth_chart()),
        ("compute_birth_chart (invalid future date)", test_birth_chart_invalid_date),
        ("geocode_place (valid)", test_geocode),
        ("geocode_place (invalid place)", test_geocode_invalid),
        ("knowledge_lookup (RAG)", test_knowledge_lookup),
    ]

    # Run transits after chart
    chart_result = None
    for name, fn in tests:
        print(f"[{name}]")
        try:
            result = fn()
            if name.startswith("compute_birth_chart (valid)"):
                chart_result = result
        except Exception as e:
            print(f"  ✗ FAILED: {e}")
            errors.append((name, str(e)))
        print()

    if chart_result:
        print("[get_daily_transits (with natal aspects)]")
        try:
            test_transits(chart_result["planets"])
        except Exception as e:
            print(f"  ✗ FAILED: {e}")
            errors.append(("get_daily_transits", str(e)))
        print()

    print("=" * 40)
    if errors:
        print(f"FAILED: {len(errors)} test(s)")
        for name, err in errors:
            print(f"  - {name}: {err}")
        sys.exit(1)
    else:
        print(f"ALL TESTS PASSED ({len(tests) + 1} suites)")
