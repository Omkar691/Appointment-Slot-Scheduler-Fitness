from concurrent.futures import ThreadPoolExecutor

import pytest

from app.errors import BookingError, ConflictError, NotFoundError

GYM, DAY = "gym-alkapuri", "04/01/2027"  # a Monday


def book(service, time, day=DAY, studio=GYM, **extra):
    return service.book(studio, "Asha", day, time, **extra)


# Overlapping
@pytest.mark.parametrize("time", ["10:00", "10:30", "09:30"])
def test_overlap_is_rejected(service, time):
    book(service, "10:00")
    with pytest.raises(ConflictError, match="clashes with a booking"):
        book(service, time)


def test_other_studio_is_independent(service):
    book(service, "10:00")
    assert book(service, "10:00", studio="yoga-fatehgunj")


def test_simultaneous_requests_book_only_once(service):
    def attempt(_):
        try:
            book(service, "10:00")
            return True
        except ConflictError:
            return False

    with ThreadPoolExecutor(8) as pool:
        assert sum(pool.map(attempt, range(8))) == 1


# Boundary
@pytest.mark.parametrize("time", ["11:15", "08:45"])
def test_gap_equal_to_buffer_is_allowed(service, time):
    book(service, "10:00")
    assert book(service, time)


@pytest.mark.parametrize("time", ["11:14", "08:46"])
def test_gap_below_buffer_is_rejected(service, time):
    book(service, "10:00")
    with pytest.raises(ConflictError):
        book(service, time)


@pytest.mark.parametrize("time", ["06:00", "21:00"])
def test_first_and_last_possible_times(service, time):
    assert book(service, time)


@pytest.mark.parametrize("time", ["05:59", "21:01"])
def test_outside_working_hours(service, time):
    with pytest.raises(BookingError, match="Outside working hours"):
        book(service, time)


# Holidays
def test_holiday_has_no_slots_and_rejects_booking(service):
    assert service.available_slots(GYM, "26/01/2027") == []
    with pytest.raises(BookingError, match="holiday"):
        book(service, "10:00", day="26/01/2027")


def test_weekly_off(service):
    with pytest.raises(BookingError, match="weekly off"):
        book(service, "08:00", day="03/01/2027", studio="yoga-fatehgunj")


# Slots and timezones
def test_slot_generation_and_removal(service):
    before = service.available_slots(GYM, DAY)
    assert before[0]["start"] == "04/01/2027 06:00 IST"
    assert before[1]["start"] == "04/01/2027 07:15 IST"
    book(service, "06:00")
    assert len(service.available_slots(GYM, DAY)) == len(before) - 1


def test_caller_timezone_is_converted(service):
    result = book(service, "04:30", zone="UTC")  # 10:00 IST
    assert result["start"] == "04/01/2027 04:30 UTC"
    with pytest.raises(ConflictError):
        book(service, "10:00")


def test_nonexistent_dst_time(service):
    with pytest.raises(BookingError, match="does not exist"):
        book(service, "02:30", day="14/03/2027", zone="America/New_York")


# Bad input
@pytest.mark.parametrize("kwargs", [
    {"time": "25:00"}, {"time": "10:00", "day": "2027-01-04"},
    {"time": "10:00", "zone": "Mars/Base"},
    {"time": "10:00", "day": "31/12/2026"},
])
def test_invalid_input(service, kwargs):
    with pytest.raises(BookingError):
        book(service, **kwargs)


def test_unknown_studio(service):
    with pytest.raises(NotFoundError):
        book(service, "10:00", studio="nope")