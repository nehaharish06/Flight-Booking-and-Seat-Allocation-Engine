import pandas as pd
from models import Session, Flight, Booking, InvalidEntry


def process_bookings():
    session = Session()

    flights = session.query(Flight).all()
    bookings_df = pd.read_csv("flight_bookings.csv")

    bookings_df["booking_date"] = pd.to_datetime(
        bookings_df["booking_date"], errors="coerce"
    )

    seat_tracker = {f.flight_id: f.seat_capacity for f in flights}

    # Clear old data
    session.query(Booking).delete()
    session.query(InvalidEntry).delete()

    for _, row in bookings_df.iterrows():
        reason = None

        if row["flight_id"] not in seat_tracker:
            reason = "Invalid Flight ID"

        elif row["seats_booked"] <= 0:
            reason = "Invalid seats_booked"

        elif pd.isna(row["booking_date"]):
            reason = "Invalid booking_date"

        if reason:
            session.add(InvalidEntry(
                booking_id=row["booking_id"],
                flight_id=row["flight_id"],
                user_id=row["user_id"],
                seats_booked=row["seats_booked"],
                booking_date=str(row["booking_date"]),
                reason=reason
            ))
            continue

        available = seat_tracker[row["flight_id"]]

        if row["seats_booked"] <= available:
            status = "CONFIRMED"
            seat_tracker[row["flight_id"]] -= row["seats_booked"]
        else:
            status = "WAITLIST"

        session.add(Booking(
            booking_id=row["booking_id"],
            flight_id=row["flight_id"],
            user_id=row["user_id"],
            seats_booked=row["seats_booked"],
            booking_date=row["booking_date"],
            status=status
        ))

    session.commit()
    session.close()