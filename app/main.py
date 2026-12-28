"""HTTP API."""
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from app.errors import BookingError
from app.locale_in import IST
from app.repository import BookingRepository
from app.service import BookingService


class BookingRequest(BaseModel):
    studio_id: str
    member_name: str
    date: str
    time: str
    timezone: str = IST


def create_app(service: BookingService | None = None) -> FastAPI:
    service = service or BookingService(BookingRepository())
    app = FastAPI(title="Slot Booking Service")

    @app.exception_handler(BookingError)
    def handle_booking_error(_: Request, error: BookingError):
        return JSONResponse({"error": str(error)}, status_code=error.status_code)

    @app.get("/studios/{studio_id}/slots")
    def list_slots(studio_id: str, date: str, timezone: str = IST):
        return service.available_slots(studio_id, date, timezone)

    @app.post("/bookings", status_code=201)
    def create_booking(body: BookingRequest):
        return service.book(body.studio_id, body.member_name,
                            body.date, body.time, body.timezone)

    return app


app = create_app()