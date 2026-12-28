"""India-specific formatting and parsing."""
from datetime import datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from app.errors import BookingError

IST = "Asia/Kolkata"


def format_number(value: int) -> str:
    """Lakh/crore grouping: 12345678 -> '1,23,45,678'."""
    sign = "-" if value < 0 else ""
    digits = str(abs(value))
    head, tail = digits[:-3], digits[-3:]
    groups = []
    while head:
        groups.insert(0, head[-2:])
        head = head[:-2]
    return sign + ",".join(groups + [tail])


def format_inr(paise: int) -> str:
    sign = "-" if paise < 0 else ""
    rupees, remainder = divmod(abs(paise), 100)
    return f"{sign}₹{format_number(rupees)}.{remainder:02d}"


def format_datetime(moment: datetime, zone_name: str = IST) -> str:
    return moment.astimezone(get_zone(zone_name)).strftime("%d/%m/%Y %H:%M %Z")


def get_zone(name: str) -> ZoneInfo:
    try:
        return ZoneInfo(name)
    except (ZoneInfoNotFoundError, ValueError):
        raise BookingError(f"Unknown timezone '{name}'. Example: {IST}")


def parse_date(text: str):
    try:
        return datetime.strptime(text, "%d/%m/%Y").date()
    except ValueError:
        raise BookingError(f"Invalid date '{text}'. Use DD/MM/YYYY, e.g. 26/01/2027")


def parse_datetime(date_text: str, time_text: str, zone_name: str = IST) -> datetime:
    day = parse_date(date_text)
    try:
        clock = datetime.strptime(time_text, "%H:%M").time()
    except ValueError:
        raise BookingError(f"Invalid time '{time_text}'. Use 24-hour HH:MM")
    zone = get_zone(zone_name)
    local = datetime.combine(day, clock, tzinfo=zone)
    # A time skipped by daylight saving does not survive a UTC round trip.
    round_trip = local.astimezone(ZoneInfo("UTC")).astimezone(zone)
    if round_trip.replace(tzinfo=None) != local.replace(tzinfo=None):
        raise BookingError(f"{time_text} does not exist on {date_text} in {zone_name}")
    return local