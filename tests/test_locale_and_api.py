import pytest
from fastapi.testclient import TestClient

from app.locale_in import format_inr, format_number
from app.main import create_app


@pytest.mark.parametrize("value, expected", [
    (999, "999"), (1000, "1,000"), (100000, "1,00,000"),
    (10000000, "1,00,00,000"), (-150000, "-1,50,000"),
])
def test_lakh_crore_grouping(value, expected):
    assert format_number(value) == expected


def test_rupee_format():
    assert format_inr(12345678905) == "₹12,34,56,789.05"


def test_api_success_then_conflict(service):
    client = TestClient(create_app(service))
    body = {"studio_id": "gym-alkapuri", "member_name": "Ravi",
            "date": "04/01/2027", "time": "10:00"}
    first = client.post("/bookings", json=body)
    assert first.status_code == 201
    assert first.json()["price"] == "₹299.00"
    second = client.post("/bookings", json=body)
    assert second.status_code == 409
    assert "Slot not available" in second.json()["error"]