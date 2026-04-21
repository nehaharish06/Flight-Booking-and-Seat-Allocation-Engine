import pandas as pd
from flask import Flask, render_template
from models import Session, Booking, InvalidEntry, Flight, engine
from process import process_bookings
from reports import generate_reports

app = Flask(__name__)

@app.route("/")
def home():
    process_bookings()
    generate_reports()

    session = Session()

    bookings = session.query(Booking).all()
    invalids = session.query(InvalidEntry).all()
    flights = session.query(Flight).all()

    # 🔗 Flight lookup map
    flight_map = {f.flight_id: f for f in flights}

    # ✅ Attach route to bookings
    booking_data = []
    for b in bookings:
        flight = flight_map.get(b.flight_id)

        booking_data.append({
            "booking_id": b.booking_id,
            "user_id": b.user_id,
            "flight_id": b.flight_id,
            "route": f"{flight.source} → {flight.destination}" if flight else "-",
            "seats_booked": b.seats_booked,
            "status": b.status
        })

    # ✅ Attach route to invalid entries
    invalid_data = []
    for i in invalids:
        flight = flight_map.get(i.flight_id)

        invalid_data.append({
            "booking_id": i.booking_id,
            "user_id": i.user_id,
            "flight_id": i.flight_id,
            "route": f"{flight.source} → {flight.destination}" if flight else "-",
            "seats_booked": i.seats_booked,
            "reason": i.reason
        })

    session.close()

    # 📊 SUMMARY (correct logic already 👍)
    bookings_df = pd.read_sql("SELECT * FROM flight_bookings", engine)
    flights_df = pd.read_sql("SELECT * FROM flights", engine)

    confirmed_df = bookings_df[bookings_df["status"] == "CONFIRMED"]

    summary = confirmed_df.groupby("flight_id")["seats_booked"].sum().reset_index()

    merged = flights_df.merge(summary, on="flight_id", how="left")
    merged["seats_booked"] = merged["seats_booked"].fillna(0)

    merged["remaining_seats"] = merged["seat_capacity"] - merged["seats_booked"]

    summary_data = merged.to_dict(orient="records")

    return render_template(
        "results.html",
        bookings=booking_data,   # ✅ updated
        invalids=invalid_data,   # ✅ updated
        summary=summary_data
    )

if __name__ == "__main__":
    app.run(debug=True)