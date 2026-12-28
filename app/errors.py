class BookingError(Exception):
    """A rule was broken. The message is safe to show to the user."""
    status_code = 400


class NotFoundError(BookingError):
    status_code = 404


class ConflictError(BookingError):
    status_code = 409