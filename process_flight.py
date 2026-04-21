import pandas as pd
from sqlalchemy import create_engine

engine = create_engine("sqlite:///flight_system.db")

# FULL PATH (safe)
flights_df = pd.read_csv(r"E:\userstory16.1\flights.csv")
bookings_df = pd.read_csv(r"E:\userstory16.1\flight_bookings.csv")

print("Flights columns:", flights_df.columns)

# Save flights
flights_df.to_sql("flights", engine, if_exists="replace", index=False)

# Convert date
bookings_df["booking_date"] = pd.to_datetime(
    bookings_df["booking_date"], errors="coerce"
)

# Seat tracker (FIXED)
seat_tracker = {
    row["flight_id"]: row["seat_capacity"]
    for _, row in flights_df.iterrows()
}

valid_bookings = []
invalid_entries = []

for _, row in bookings_df.iterrows():
    booking = row.to_dict()
    reason = None

    if row["flight_id"] not in seat_tracker:
        reason = "Invalid Flight ID"

    elif row["seats_booked"] <= 0:
        reason = "Invalid seats_booked"

    elif pd.isna(row["booking_date"]):
        reason = "Invalid booking_date"

    if reason:
        booking["reason"] = reason
        invalid_entries.append(booking)
        continue

    available = seat_tracker[row["flight_id"]]

    if row["seats_booked"] <= available:
        booking["status"] = "CONFIRMED"
        seat_tracker[row["flight_id"]] -= row["seats_booked"]
    else:
        booking["status"] = "WAITLIST"

    valid_bookings.append(booking)

pd.DataFrame(valid_bookings).to_sql("flight_bookings", engine, if_exists="replace", index=False)
pd.DataFrame(invalid_entries).to_sql("invalid_entries", engine, if_exists="replace", index=False)

print(" DONE!!!")