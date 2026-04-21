import pandas as pd
from models import engine


def generate_reports():

    # LOAD DATA FROM DB (THIS WAS MISSING)
    flights_df = pd.read_sql("SELECT * FROM flights", engine)
    bookings_df = pd.read_sql("SELECT * FROM flight_bookings", engine)

    #  ONLY CONFIRMED BOOKINGS
    confirmed_df = bookings_df[bookings_df["status"] == "CONFIRMED"]

    summary = confirmed_df.groupby("flight_id")["seats_booked"].sum().reset_index()

    #  MERGE WITH FLIGHTS
    merged = flights_df.merge(summary, on="flight_id", how="left")

    merged["seats_booked"] = merged["seats_booked"].fillna(0)

    merged["remaining_seats"] = merged["seat_capacity"] - merged["seats_booked"]

    #  SAFETY (optional but good)
    merged["remaining_seats"] = merged["remaining_seats"].clip(lower=0)

    #  SAVE CSV
    merged.to_csv("flight_seat_summary.csv", index=False)
    bookings_df.to_csv("booking_status_report.csv", index=False)

    print(" Reports generated!!")