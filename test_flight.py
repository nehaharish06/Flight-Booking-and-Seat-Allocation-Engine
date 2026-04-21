import unittest
from unittest.mock import patch
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from models import Base, Flight, Booking, InvalidEntry
import process


class TestFlightSystem(unittest.TestCase):

    def setUp(self):
        """Create in-memory DB (SAFE)"""
        self.engine = create_engine("sqlite:///:memory:")
        TestingSession = sessionmaker(bind=self.engine)

        # Create tables
        Base.metadata.create_all(self.engine)

        # Replace real Session with test session
        self.session = TestingSession()
        process.Session = TestingSession   

        # Insert mock flights
        self.session.add_all([
            Flight(flight_id="F001", airline="AirIndia", source="Delhi", destination="Mumbai", seat_capacity=5),
            Flight(flight_id="F002", airline="Indigo", source="Hyd", destination="Blr", seat_capacity=2),
        ])
        self.session.commit()

    def tearDown(self):
        self.session.close()

    #  Helper to mock CSV
    def run_with_mock_csv(self, df):
        with patch("pandas.read_csv", return_value=df):
            process.process_bookings()

    #  1. Invalid flight rejected
    def test_invalid_flight_rejected(self):
        df = pd.DataFrame([
            ["B001", "F999", "U001", 2, "2024-11-01"]
        ], columns=["booking_id", "flight_id", "user_id", "seats_booked", "booking_date"])

        self.run_with_mock_csv(df)

        invalid = self.session.query(InvalidEntry).all()

        self.assertEqual(len(invalid), 1)
        self.assertEqual(invalid[0].reason, "Invalid Flight ID")

    #  2. Negative seats rejected
    def test_negative_seats_rejected(self):
        df = pd.DataFrame([
            ["B002", "F001", "U002", -1, "2024-11-01"]
        ], columns=["booking_id", "flight_id", "user_id", "seats_booked", "booking_date"])

        self.run_with_mock_csv(df)

        invalid = self.session.query(InvalidEntry).all()

        self.assertEqual(len(invalid), 1)
        self.assertEqual(invalid[0].reason, "Invalid seats_booked")

    #  3. Seat allocation (CONFIRMED)
    def test_seat_allocation(self):
        df = pd.DataFrame([
            ["B003", "F001", "U003", 2, "2024-11-01"]
        ], columns=["booking_id", "flight_id", "user_id", "seats_booked", "booking_date"])

        self.run_with_mock_csv(df)

        booking = self.session.query(Booking).first()

        self.assertEqual(booking.status, "CONFIRMED")

    #  4. Waitlist logic
    def test_waitlist_logic(self):
        df = pd.DataFrame([
            ["B004", "F002", "U004", 5, "2024-11-01"]
        ], columns=["booking_id", "flight_id", "user_id", "seats_booked", "booking_date"])

        self.run_with_mock_csv(df)

        booking = self.session.query(Booking).first()

        self.assertEqual(booking.status, "WAITLIST")

    #  5. Remaining seats calculation
    def test_remaining_seats_calculation(self):
        df = pd.DataFrame([
            ["B005", "F001", "U005", 2, "2024-11-01"],
            ["B006", "F001", "U006", 1, "2024-11-01"]
        ], columns=["booking_id", "flight_id", "user_id", "seats_booked", "booking_date"])

        self.run_with_mock_csv(df)

        bookings = self.session.query(Booking).filter_by(flight_id="F001").all()

        total = sum(
            b.seats_booked for b in bookings if b.status == "CONFIRMED"
        )

        self.assertEqual(total, 3)


if __name__ == "__main__":
    unittest.main()