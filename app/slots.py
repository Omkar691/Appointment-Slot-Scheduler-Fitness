"""Pure scheduling rules: no database, easy to test."""
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from app.config import Studio
from app.errors import BookingError
from app.locale_in import format_datetime

UTC = ZoneInfo("UTC")


def working_window(studio: Studio, day: date):
    """Opening and closing moments in UTC. Raises if the studio is closed."""
    if day in studio.holidays:
        raise BookingError(f"{studio.name} is closed on {day:%d/%m/%Y} (holiday)")
    if day.weekday() not in studio.hours:
        raise BookingError(f"{studio.name} is closed on {day:%d/%m/%Y} (weekly off)")
    zone = ZoneInfo(studio.timezone)
    return tuple(
        datetime.combine(day, clock, tzinfo=zone).astimezone(UTC)
        for clock in studio.hours[day.weekday()]
    )


def overlaps(start, end, other_start, other_end, buffer_minutes: int) -> bool:
    buffer = timedelta(minutes=buffer_minutes)
    return start < other_end + buffer and other_start < end + buffer


def find_conflict(studio: Studio, start, end, booked):
    """booked is a list of (start, end). Returns the first clash or None."""
    for other_start, other_end in booked:
        if overlaps(start, end, other_start, other_end, studio.buffer_minutes):
            return other_start, other_end
    return None


def generate_slots(studio: Studio, day: date, booked, now: datetime):
    try:
        opens, closes = working_window(studio, day)
    except BookingError:
        return []
    length = timedelta(minutes=studio.slot_minutes)
    step = length + timedelta(minutes=studio.buffer_minutes)
    slots, start = [], opens
    while start + length <= closes:
        if start > now and not find_conflict(studio, start, start + length, booked):
            slots.append((start, start + length))
        start += step
    return slots


def validate_booking_time(studio: Studio, start: datetime, now: datetime):
    """Return (start, end) in UTC, or explain why the time is not allowed."""
    start = start.astimezone(UTC)
    end = start + timedelta(minutes=studio.slot_minutes)
    if start <= now:
        raise BookingError("Cannot book a time in the past")
    local_day = start.astimezone(ZoneInfo(studio.timezone)).date()
    opens, closes = working_window(studio, local_day)
    if start < opens or end > closes:
        raise BookingError(
            f"Outside working hours: {studio.name} is open from "
            f"{format_datetime(opens, studio.timezone)} to "
            f"{format_datetime(closes, studio.timezone)}"
        )
    return start, end