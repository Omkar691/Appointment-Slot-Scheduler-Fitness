"""Studio settings. Edit this file to add studios or holidays."""
from dataclasses import dataclass
from datetime import date, time


@dataclass(frozen=True)
class Studio:
    id: str
    name: str
    hours: dict  # weekday (0=Mon) -> (opens, closes); a missing day is closed
    holidays: frozenset
    slot_minutes: int
    buffer_minutes: int
    price_paise: int
    timezone: str = "Asia/Kolkata"


NATIONAL_HOLIDAYS = frozenset({date(2027, 1, 26), date(2027, 8, 15), date(2027, 10, 2)})

STUDIOS = {
    studio.id: studio
    for studio in (
        Studio("gym-alkapuri", "Alkapuri Gym",
               {day: (time(6), time(22)) for day in range(7)},
               NATIONAL_HOLIDAYS, 60, 15, 29900),
        Studio("yoga-fatehgunj", "Fatehgunj Yoga",
               {day: (time(7), time(12)) for day in range(6)},  # Sunday off
               NATIONAL_HOLIDAYS, 45, 10, 45000),
    )
}