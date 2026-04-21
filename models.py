from sqlalchemy import create_engine, Column, String, Integer, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker

Base = declarative_base()
engine = create_engine("sqlite:///flight_system.db")
Session = sessionmaker(bind=engine)

class Flight(Base):
    __tablename__ = "flights"

    flight_id = Column(String, primary_key=True)
    airline = Column(String)
    source = Column(String)
    destination = Column(String)
    seat_capacity = Column(Integer)


class Booking(Base):
    __tablename__ = "flight_bookings"

    booking_id = Column(String, primary_key=True)
    flight_id = Column(String)
    user_id = Column(String)
    seats_booked = Column(Integer)
    booking_date = Column(DateTime)
    status = Column(String)
    


class InvalidEntry(Base):
    __tablename__ = "invalid_entries"

    booking_id = Column(String, primary_key=True)
    flight_id = Column(String)
    user_id = Column(String)
    seats_booked = Column(Integer)
    booking_date = Column(String)
    reason = Column(String)


Base.metadata.create_all(engine)