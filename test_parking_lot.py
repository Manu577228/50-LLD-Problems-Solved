import importlib.util
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

path = Path(__file__).with_name("06.DesignAParkingLot.py")
spec = importlib.util.spec_from_file_location("parking", path)
parking = importlib.util.module_from_spec(spec)
spec.loader.exec_module(parking)


def car(plate):
    return parking.Vehicle(plate, parking.VehicleType.CAR)


class ParkingLotTests(unittest.TestCase):
    def setUp(self):
        self.lot = parking.ParkingLot.create_demo_lot(1, 8)  # 6 slots fit a car

    def test_park_and_leave(self):
        ticket = self.lot.park_vehicle(car("A"))
        self.assertEqual(self.lot.status()["occupied"], 1)
        self.assertEqual(self.lot.leave(ticket.ticket_id)["fee"], 10)
        self.assertEqual(self.lot.status()["occupied"], 0)
        self.assertIsNone(self.lot.leave(ticket.ticket_id))

    def test_duplicate_vehicle_gets_same_ticket(self):
        first = self.lot.park_vehicle(car("A"))
        self.assertIs(self.lot.park_vehicle(car("A")), first)
        self.assertEqual(self.lot.status()["occupied"], 1)

    def test_fee_boundaries(self):
        cases = [(-5, 10), (0, 10), (0.5, 10), (3600, 10),
                 (3600.5, 20), (7200, 20), (86400, 240)]
        for seconds, fee in cases:
            with self.subTest(seconds=seconds):
                with patch.object(parking.time, "time", return_value=10000.0):
                    ticket = self.lot.park_vehicle(car("A"))
                with patch.object(parking.time, "time", return_value=10000.0 + seconds):
                    self.assertEqual(self.lot.leave(ticket.ticket_id)["fee"], fee)

    def test_id_collision_is_retried(self):
        class FakeId:
            def __init__(self, value):
                self.hex = value
        ids = [FakeId("x"), FakeId("x"), FakeId("y")]
        with patch.object(parking.uuid, "uuid4", side_effect=ids):
            self.assertEqual(self.lot.park_vehicle(car("A")).ticket_id, "x")
            self.assertEqual(self.lot.park_vehicle(car("B")).ticket_id, "y")

    def test_concurrent_parking(self):
        with ThreadPoolExecutor(max_workers=20) as pool:
            results = list(pool.map(lambda i: self.lot.park_vehicle(car(f"P{i}")), range(50)))
        tickets = [t for t in results if t]
        self.assertEqual(len(tickets), 6)
        self.assertEqual(len({t.slot_id for t in tickets}), 6)

    def test_reject_empty_and_whitespace_plates(self):
        for invalid in ["", "   ", "\t\n"]:
            with self.subTest(plate=repr(invalid)):
                with self.assertRaises(ValueError):
                    car(invalid)

    def test_strip_whitespace_and_prevent_duplicate_tickets(self):
        v1 = car("  KA01AA1111  ")
        self.assertEqual(v1.plate, "KA01AA1111")
        t1 = self.lot.park_vehicle(v1)
        self.assertEqual(t1.plate, "KA01AA1111")

        t2 = self.lot.park_vehicle(car("KA01AA1111"))
        t3 = self.lot.park_vehicle(car("\tKA01AA1111\n"))
        self.assertIs(t2, t1)
        self.assertIs(t3, t1)
        self.assertEqual(self.lot.status()["occupied"], 1)

    def test_find_by_plate_normalization(self):
        ticket = self.lot.park_vehicle(car("  DL01BB2222 "))
        self.assertIs(self.lot.find_by_plate("DL01BB2222"), ticket)
        self.assertIs(self.lot.find_by_plate("  DL01BB2222\t"), ticket)
        self.assertIsNone(self.lot.find_by_plate(""))
        self.assertIsNone(self.lot.find_by_plate("   "))


if __name__ == "__main__":
    unittest.main()
    
    # lknelkw
