import datetime
import json
from typing import Dict, List, Optional
from enum import Enum
import os


class RoomType(Enum):
    DORMITORY = "Dormitory"
    PRIVATE = "Private"
    SHARED = "Shared"


class RoomStatus(Enum):
    AVAILABLE = "Available"
    OCCUPIED = "Occupied"
    MAINTENANCE = "Maintenance"
    RESERVED = "Reserved"


class BookingStatus(Enum):
    CONFIRMED = "Confirmed"
    CHECKED_IN = "Checked In"
    CHECKED_OUT = "Checked Out"
    CANCELLED = "Cancelled"


class Room:
    def __init__(self, room_id: str, room_type: RoomType, capacity: int, price_per_night: float):
        self.room_id = room_id
        self.room_type = room_type
        self.capacity = capacity
        self.price_per_night = price_per_night
        self.status = RoomStatus.AVAILABLE
        self.current_guests = []

    def to_dict(self):
        return {
            "room_id": self.room_id,
            "room_type": self.room_type.value,
            "capacity": self.capacity,
            "price_per_night": self.price_per_night,
            "status": self.status.value,
            "current_guests": self.current_guests,
        }

    @classmethod
    def from_dict(cls, data):
        room = cls(
            data["room_id"],
            RoomType(data["room_type"]),
            data["capacity"],
            data["price_per_night"],
        )
        room.status = RoomStatus(data["status"])
        room.current_guests = data["current_guests"]
        return room


class Guest:
    def __init__(self, guest_id: str, name: str, email: str, phone: str, id_number: str, address: str = ""):
        self.guest_id = guest_id
        self.name = name
        self.email = email
        self.phone = phone
        self.id_number = id_number
        self.address = address
        self.booking_history = []

    def to_dict(self):
        return {
            "guest_id": self.guest_id,
            "name": self.name,
            "email": self.email,
            "phone": self.phone,
            "id_number": self.id_number,
            "address": self.address,
            "booking_history": self.booking_history,
        }

    @classmethod
    def from_dict(cls, data):
        guest = cls(
            data["guest_id"],
            data["name"],
            data["email"],
            data["phone"],
            data["id_number"],
            data.get("address", ""),
        )
        guest.booking_history = data.get("booking_history", [])
        return guest


class Booking:
    def __init__(
        self,
        booking_id: str,
        guest_id: str,
        room_id: str,
        check_in_date: datetime.date,
        check_out_date: datetime.date,
        num_guests: int,
        total_amount: float,
    ):
        self.booking_id = booking_id
        self.guest_id = guest_id
        self.room_id = room_id
        self.check_in_date = check_in_date
        self.check_out_date = check_out_date
        self.num_guests = num_guests
        self.total_amount = total_amount
        self.status = BookingStatus.CONFIRMED
        self.created_at = datetime.datetime.now()
        self.checked_in_at = None
        self.checked_out_at = None

    def to_dict(self):
        return {
            "booking_id": self.booking_id,
            "guest_id": self.guest_id,
            "room_id": self.room_id,
            "check_in_date": self.check_in_date.isoformat(),
            "check_out_date": self.check_out_date.isoformat(),
            "num_guests": self.num_guests,
            "total_amount": self.total_amount,
            "status": self.status.value,
            "created_at": self.created_at.isoformat(),
            "checked_in_at": self.checked_in_at.isoformat() if self.checked_in_at else None,
            "checked_out_at": self.checked_out_at.isoformat() if self.checked_out_at else None,
        }

    @classmethod
    def from_dict(cls, data):
        booking = cls(
            data["booking_id"],
            data["guest_id"],
            data["room_id"],
            datetime.date.fromisoformat(data["check_in_date"]),
            datetime.date.fromisoformat(data["check_out_date"]),
            data["num_guests"],
            data["total_amount"],
        )
        booking.status = BookingStatus(data["status"])
        booking.created_at = datetime.datetime.fromisoformat(data["created_at"])
        if data.get("checked_in_at"):
            booking.checked_in_at = datetime.datetime.fromisoformat(data["checked_in_at"])
        if data.get("checked_out_at"):
            booking.checked_out_at = datetime.datetime.fromisoformat(data["checked_out_at"])
        return booking


class HostelManagementSystem:
    def __init__(self, data_file: str = "hostel_data.json"):
        self.data_file = data_file
        self.rooms: Dict[str, Room] = {}
        self.guests: Dict[str, Guest] = {}
        self.bookings: Dict[str, Booking] = {}
        self.load_data()

    def save_data(self):
        data = {
            "rooms": {rid: room.to_dict() for rid, room in self.rooms.items()},
            "guests": {gid: guest.to_dict() for gid, guest in self.guests.items()},
            "bookings": {bid: booking.to_dict() for bid, booking in self.bookings.items()},
        }

        with open(self.data_file, "w") as f:
            json.dump(data, f, indent=2)

    def load_data(self):
        if not os.path.exists(self.data_file):
            self._initialize_sample_data()
            return

        try:
            with open(self.data_file, "r") as f:
                data = json.load(f)

            for rid, room_data in data.get("rooms", {}).items():
                self.rooms[rid] = Room.from_dict(room_data)

            for gid, guest_data in data.get("guests", {}).items():
                self.guests[gid] = Guest.from_dict(guest_data)

            for bid, booking_data in data.get("bookings", {}).items():
                self.bookings[bid] = Booking.from_dict(booking_data)

        except Exception:
            self._initialize_sample_data()

    def _initialize_sample_data(self):
        sample_rooms = [
            Room("D001", RoomType.DORMITORY, 8, 25.0),
            Room("P001", RoomType.PRIVATE, 2, 80.0),
            Room("S001", RoomType.SHARED, 4, 45.0),
        ]

        for room in sample_rooms:
            self.rooms[room.room_id] = room

        self.save_data()


# ------------------ CLI ------------------

class HostelCLI:
    def __init__(self):
        self.hostel = HostelManagementSystem()

    def run(self):
        print("🎉 Welcome to Hostel Management System!")
        print("System is running successfully!")


# ------------------ MAIN ------------------

if __name__ == "__main__":
    app = HostelCLI()
    app.run()