![alt text](<TASK 1 MaMo Technolabs-1.png>)


# MaMo Technolabs

# Slot Booking Service

Book time slots at gyms and yoga studios. Built with Python, FastAPI and SQLite.

## Features
- Creates slots from working hours, holidays and buffer time
- Rejects double bookings with a clear error message
- Converts timezones (IST by default)
- Uses Indian formats: ₹, lakh/crore, DD/MM/YYYY

## Setup
Needs Python 3.10 or newer.

    python -m venv .venv
    .venv\Scripts\activate          # Windows
    source .venv/bin/activate       # Mac / Linux
    pip install -r requirements.txt

## Run
    uvicorn app.main:app --reload

Then open http://127.0.0.1:8000/docs

## Example booking
Send this to `POST /bookings`:

    {"studio_id": "gym-alkapuri", "member_name": "Asha", "date": "04/01/2027", "time": "10:00"}

To see free slots: `GET /studios/gym-alkapuri/slots?date=04/01/2027`

Studio IDs are `gym-alkapuri` and `yoga-fatehgunj`. Use a future date.

## Test
    pytest -v

Covers overlapping, boundary and holiday cases.

![Test report](test-report.png)

## Design
See [DESIGN.md](DESIGN.md).

## Limits
- One booking per studio at a time
- No login or payment
- Studios and holidays (2027 sample) are set in `app/config.py`
