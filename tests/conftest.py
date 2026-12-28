from datetime import datetime

import pytest

from app.repository import BookingRepository
from app.service import BookingService
from app.slots import UTC

FIXED_NOW = datetime(2027, 1, 1, tzinfo=UTC)


@pytest.fixture
def service(tmp_path):
    repository = BookingRepository(str(tmp_path / "test.db"))
    return BookingService(repository, clock=lambda: FIXED_NOW)