from datetime import datetime, timedelta, timezone


def make_event(code: str, starts_in: timedelta, **overrides) -> dict:
    """A stored event document that starts the given time from now.

    Pass keyword arguments such as name="Jazz Night" to change any field.
    """
    event = {
        "code": code,
        "name": "Rock Night",
        "venue": "City Arena",
        "category": "concert",
        "starts_at": datetime.now(timezone.utc) + starts_in,
        "ticket_price": 499.0,
        "seats_available": 100,
    }
    return {**event, **overrides}