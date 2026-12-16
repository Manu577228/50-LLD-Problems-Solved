"""
Parking Lot system (single file).

Supports multiple levels and slot sizes. Vehicles can park, leave, and the
lot can display its current status. Thread-safe via a single lock.

Slot sizes:   1 = small (motorcycle), 2 = medium (car), 3 = large (bus)
A vehicle can use any slot whose size is >= its minimum requirement.
Vehicles are placed in the smallest slot that fits (best-fit), so large
slots are preserved for large vehicles.
"""

import math
import threading
import time
import uuid
from enum import Enum
from typing import Dict, List, Optional

HOURLY_RATE = 10  # currency units per started hour (minimum one hour)


class VehicleType(Enum):
    MOTORCYCLE = 1
    CAR = 2
    BUS = 3


# Smallest slot size each vehicle type can use
VEHICLE_TO_MIN_SLOT: Dict[VehicleType, int] = {
    VehicleType.MOTORCYCLE: 1,
    VehicleType.CAR: 2,
    VehicleType.BUS: 3,
}


class Vehicle:
    def __init__(self, plate: str, vtype: VehicleType):
        if not plate:
            raise ValueError("plate must be a non-empty string")
        self.plate = plate
        self.vtype = vtype

    def __repr__(self) -> str:
        return f"Vehicle({self.plate}, {self.vtype.name})"


class ParkingSlot:
    def __init__(self, slot_id: str, size: int, level_id: int):
        self.slot_id = slot_id
        self.size = size
        self.level_id = level_id
        self.occupied_by: Optional[Vehicle] = None

    def is_free(self) -> bool:
        return self.occupied_by is None

    def fits(self, vehicle: Vehicle) -> bool:
        return self.is_free() and self.size >= VEHICLE_TO_MIN_SLOT[vehicle.vtype]

    def __repr__(self) -> str:
        occ = self.occupied_by.plate if self.occupied_by else "Free"
        return f"Slot({self.slot_id}, size={self.size}, occ={occ})"


class Level:
    def __init__(self, level_id: int, slots: List[ParkingSlot]):
        self.level_id = level_id
        self.slots = slots


class Ticket:
    def __init__(self, ticket_id: str, plate: str, slot_id: str, parked_at: float):
        self.ticket_id = ticket_id
        self.plate = plate
        self.slot_id = slot_id
        self.parked_at = parked_at

    def __repr__(self) -> str:
        return (f"Ticket({self.ticket_id}, plate={self.plate}, "
                f"slot={self.slot_id}, at={self.parked_at})")


class ParkingLot:
    def __init__(self, levels: List[Level]):
        self.levels = levels
        self.ticket_map: Dict[str, Ticket] = {}   # ticket_id -> Ticket
        self.plate_map: Dict[str, str] = {}       # plate -> ticket_id
        self._slot_index: Dict[str, ParkingSlot] = {
            slot.slot_id: slot for lvl in levels for slot in lvl.slots
        }
        self.lock = threading.Lock()

    @classmethod
    def create_demo_lot(cls, level_count: int = 2, slots_per_level: int = 10) -> "ParkingLot":
        """
        Builds a lot where each level has:
          - first 2 slots: size 1 (motorcycle)
          - middle slots:  size 2 (car)
          - last 2 slots:  size 3 (bus)
        """
        if level_count < 1:
            raise ValueError("level_count must be at least 1")
        if slots_per_level < 4:
            raise ValueError("slots_per_level must be at least 4")

        levels = []
        for li in range(level_count):
            slots = []
            for si in range(slots_per_level):
                if si < 2:
                    size = 1
                elif si < slots_per_level - 2:
                    size = 2
                else:
                    size = 3
                slot_id = f"L{li + 1}-S{si + 1}"
                slots.append(ParkingSlot(slot_id, size, li + 1))
            levels.append(Level(li + 1, slots))
        return cls(levels)

    def _generate_ticket_id(self) -> str:
        # Called with the lock held. Retry on the (rare) collision.
        while True:
            tid = uuid.uuid4().hex[:8]
            if tid not in self.ticket_map:
                return tid

    def park_vehicle(self, vehicle: Vehicle) -> Optional[Ticket]:
        """
        Parks the vehicle in the smallest free slot that fits.
        Returns the existing ticket if the plate is already parked,
        or None if no suitable slot is available.
        """
        with self.lock:
            if vehicle.plate in self.plate_map:
                return self.ticket_map[self.plate_map[vehicle.plate]]

            best: Optional[ParkingSlot] = None
            for lvl in self.levels:
                for slot in lvl.slots:
                    if slot.fits(vehicle) and (best is None or slot.size < best.size):
                        best = slot

            if best is None:
                return None

            best.occupied_by = vehicle
            ticket = Ticket(self._generate_ticket_id(), vehicle.plate,
                            best.slot_id, time.time())
            self.ticket_map[ticket.ticket_id] = ticket
            self.plate_map[vehicle.plate] = ticket.ticket_id
            return ticket

    @staticmethod
    def calculate_fee(parked_seconds: float) -> int:
        """Charges HOURLY_RATE per started hour, with a one-hour minimum."""
        hours = max(1, math.ceil(parked_seconds / 3600))
        return hours * HOURLY_RATE

    def leave(self, ticket_id: str) -> Optional[dict]:
        """
        Frees the slot for the given ticket and returns the receipt.
        Returns None if the ticket is invalid.
        """
        with self.lock:
            ticket = self.ticket_map.get(ticket_id)
            if ticket is None:
                return None

            self._slot_index[ticket.slot_id].occupied_by = None

            parked_seconds = time.time() - ticket.parked_at
            del self.ticket_map[ticket_id]
            del self.plate_map[ticket.plate]

            return {
                "ticket": ticket,
                "fee": self.calculate_fee(parked_seconds),
                "duration_seconds": int(parked_seconds),
            }

    def find_by_plate(self, plate: str) -> Optional[Ticket]:
        with self.lock:
            tid = self.plate_map.get(plate)
            return self.ticket_map.get(tid) if tid else None

    def status(self) -> dict:
        with self.lock:
            total = 0
            free = 0
            per_level = {}
            for lvl in self.levels:
                lvl_total = len(lvl.slots)
                lvl_free = sum(1 for s in lvl.slots if s.is_free())
                per_level[lvl.level_id] = {"total": lvl_total, "free": lvl_free}
                total += lvl_total
                free += lvl_free
            return {
                "total_slots": total,
                "free_slots": free,
                "occupied": total - free,
                "per_level": per_level,
            }

    def dump_slots(self) -> str:
        with self.lock:
            lines = []
            for lvl in self.levels:
                lines.append(f"Level {lvl.level_id}:")
                for s in lvl.slots:
                    occ = s.occupied_by.plate if s.occupied_by else "Free"
                    lines.append(f"  {s.slot_id} size={s.size} -> {occ}")
            return "\n".join(lines)


def demo_scenario() -> None:
    pl = ParkingLot.create_demo_lot(level_count=2, slots_per_level=8)
    print("=== Parking Lot Created ===")
    print(pl.status())
    print()

    vehicles = [
        Vehicle("KA01AA1111", VehicleType.CAR),
        Vehicle("KA01BB2222", VehicleType.CAR),
        Vehicle("KA01CC3333", VehicleType.MOTORCYCLE),
        Vehicle("KA01DD4444", VehicleType.BUS),
    ]
    tickets = []
    for v in vehicles:
        t = pl.park_vehicle(v)
        if t:
            print(f"Parked {v.plate} as {v.vtype.name} -> ticket {t.ticket_id} slot {t.slot_id}")
            tickets.append(t)
        else:
            print(f"No space for {v.plate} ({v.vtype.name})")
    print()

    print("Status after parking:", pl.status())
    print()
    print("Slot dump:\n" + pl.dump_slots())
    print()

    time.sleep(1.2)  # small pause so the duration is non-zero
    if tickets:
        result = pl.leave(tickets[0].ticket_id)
        if result:
            print(f"Vehicle {result['ticket'].plate} left. "
                  f"Fee: {result['fee']} Duration(s): {result['duration_seconds']}")
        else:
            print("Invalid ticket for leaving.")
    print()

    print("Final status:", pl.status())
    print()
    print("Final slot dump:\n" + pl.dump_slots())


def run_tests() -> None:
    # 1. Best-fit: a motorcycle should take a size-1 slot, not a size-3 slot
    pl = ParkingLot.create_demo_lot(level_count=1, slots_per_level=4)
    t = pl.park_vehicle(Vehicle("M1", VehicleType.MOTORCYCLE))
    assert pl._slot_index[t.slot_id].size == 1, "motorcycle should use smallest slot"

    # 2. A bus cannot park in a size-2 slot
    pl = ParkingLot.create_demo_lot(level_count=1, slots_per_level=4)
    pl.park_vehicle(Vehicle("B1", VehicleType.BUS))
    pl.park_vehicle(Vehicle("B2", VehicleType.BUS))  # only 2 size-3 slots in 4-slot level
    assert pl.park_vehicle(Vehicle("B3", VehicleType.BUS)) is None, "no room for third bus"

    # 3. Same plate parked twice returns the same ticket
    pl = ParkingLot.create_demo_lot()
    t1 = pl.park_vehicle(Vehicle("C1", VehicleType.CAR))
    t2 = pl.park_vehicle(Vehicle("C1", VehicleType.CAR))
    assert t1.ticket_id == t2.ticket_id

    # 4. Leaving frees the slot and invalidates the ticket
    res = pl.leave(t1.ticket_id)
    assert res is not None and res["fee"] == HOURLY_RATE
    assert pl.leave(t1.ticket_id) is None
    assert pl.find_by_plate("C1") is None
    assert pl.status()["occupied"] == 0

    # 5. Fee: one-hour minimum, then per started hour
    assert ParkingLot.calculate_fee(0) == HOURLY_RATE
    assert ParkingLot.calculate_fee(3600) == HOURLY_RATE
    assert ParkingLot.calculate_fee(3601) == 2 * HOURLY_RATE

    # 6. Invalid constructor input is rejected
    try:
        ParkingLot.create_demo_lot(slots_per_level=2)
        raise AssertionError("expected ValueError")
    except ValueError:
        pass

    print("All tests passed.")


if __name__ == "__main__":
    run_tests()
    print()
    demo_scenario()
