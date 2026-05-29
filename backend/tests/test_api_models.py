"""
Unit tests for API request validation models.
All tests run offline — no API key required.
"""
import pytest
from pydantic import ValidationError
from app.api.models import BirthDetailsInput, ChatRequest


class TestBirthDetailsInput:

    def test_valid_full_details(self):
        b = BirthDetailsInput(date="1990-04-10", time="12:30", place="Mumbai, India")
        assert b.date == "1990-04-10"
        assert b.time == "12:30"
        assert b.place == "Mumbai, India"

    def test_valid_no_time(self):
        b = BirthDetailsInput(date="1990-04-10", time=None, place="London")
        assert b.time is None

    def test_invalid_date_format(self):
        with pytest.raises(ValidationError) as exc:
            BirthDetailsInput(date="10/04/1990", time="12:00", place="London")
        assert "date" in str(exc.value).lower() or "invalid" in str(exc.value).lower()

    def test_future_date_rejected(self):
        with pytest.raises(ValidationError):
            BirthDetailsInput(date="2099-01-01", time="12:00", place="London")

    def test_too_old_date_rejected(self):
        with pytest.raises(ValidationError):
            BirthDetailsInput(date="1800-01-01", time="12:00", place="London")

    def test_impossible_date_rejected(self):
        """Feb 30 does not exist."""
        with pytest.raises(ValidationError):
            BirthDetailsInput(date="1990-02-30", time="12:00", place="London")

    def test_invalid_time_format(self):
        with pytest.raises(ValidationError):
            BirthDetailsInput(date="1990-04-10", time="25:00", place="London")

    def test_invalid_time_minutes(self):
        with pytest.raises(ValidationError):
            BirthDetailsInput(date="1990-04-10", time="12:60", place="London")

    def test_time_wrong_format(self):
        with pytest.raises(ValidationError):
            BirthDetailsInput(date="1990-04-10", time="12:00:00", place="London")

    def test_empty_place_rejected(self):
        with pytest.raises(ValidationError):
            BirthDetailsInput(date="1990-04-10", time="12:00", place="")

    def test_whitespace_place_rejected(self):
        with pytest.raises(ValidationError):
            BirthDetailsInput(date="1990-04-10", time="12:00", place="   ")

    def test_place_too_long_rejected(self):
        with pytest.raises(ValidationError):
            BirthDetailsInput(date="1990-04-10", time="12:00", place="x" * 201)

    def test_place_is_stripped(self):
        b = BirthDetailsInput(date="1990-04-10", time="12:00", place="  London  ")
        assert b.place == "London"

    def test_valid_midnight_time(self):
        b = BirthDetailsInput(date="1990-04-10", time="00:00", place="London")
        assert b.time == "00:00"

    def test_valid_end_of_day_time(self):
        b = BirthDetailsInput(date="1990-04-10", time="23:59", place="London")
        assert b.time == "23:59"


class TestChatRequest:

    def test_valid_request(self):
        r = ChatRequest(message="Hello", session_id="abc-123")
        assert r.message == "Hello"
        assert r.session_id == "abc-123"
        assert r.birth_details is None

    def test_empty_message_rejected(self):
        with pytest.raises(ValidationError):
            ChatRequest(message="", session_id="abc-123")

    def test_message_too_long_rejected(self):
        with pytest.raises(ValidationError):
            ChatRequest(message="x" * 2001, session_id="abc-123")

    def test_with_birth_details(self):
        r = ChatRequest(
            message="What's my chart?",
            session_id="abc-123",
            birth_details={"date": "1990-04-10", "time": "12:00", "place": "London"},
        )
        assert r.birth_details is not None
        assert r.birth_details.date == "1990-04-10"
