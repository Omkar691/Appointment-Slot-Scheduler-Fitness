"""Connects the rules to the storage."""
from datetime import datetime

from app import slots
from app.config import STUDIOS
from app.errors import BookingError, ConflictError, NotFoundError
from app.locale_in import IST, format_datetime, format_inr, parse_date, parse_datetime


class BookingService:
    def __init__(self, repository, studios=STUDIOS, clock=None):
        self.repository = repository
        self.studios = studios
        self.clock = clock or (lambda: datetime.now(slots.UTC))

    def _studio(self, studio_id):
        if studio_id not in self.studios:
            raise NotFoundError(f"Studio '{studio_id}' not found")
        return self.studios[studio_id]

    def available_slots(self, studio_id, date_text, zone=IST):
        studio = self._studio(studio_id)
        found = slots.generate_slots(
            studio, parse_date(date_text),
            self.repository.booked_times(studio_id), self.clock())
        return [
            {"start": format_datetime(start, zone), "end": format_datetime(end, zone),
             "price": format_inr(studio.price_paise)}
            for start, end in found
        ]

    def book(self, studio_id, member_name, date_text, time_text, zone=IST):
        studio = self._studio(studio_id)
        if not member_name.strip():
            raise BookingError("Member name is required")
        requested = parse_datetime(date_text, time_text, zone)
        start, end = slots.validate_booking_time(studio, requested, self.clock())

        def check(booked):
            clash = slots.find_conflict(studio, start, end, booked)
            if clash:
                raise ConflictError(
                    f"Slot not available: clashes with a booking from "
                    f"{format_datetime(clash[0], zone)} to "
                    f"{format_datetime(clash[1], zone)} "
                    f"({studio.buffer_minutes} min buffer required)")

        booking_id = self.repository.add_if_free(
            studio_id, member_name.strip(), start, end, studio.price_paise, check)
        return {"booking_id": booking_id, "studio": studio.name,
                "member_name": member_name.strip(),
                "start": format_datetime(start, zone),
                "end": format_datetime(end, zone),
                "price": format_inr(studio.price_paise)}