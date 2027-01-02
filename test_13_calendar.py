import importlib.util
import unittest
from pathlib import Path

path = Path(__file__).with_name("13.DesignACalendarORBookingScheduler.py")
spec = importlib.util.spec_from_file_location("calendar_scheduler", path)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class CalendarTests(unittest.TestCase):
    def setUp(self):
        self.cal = module.Calendar()
        self.cal.add_booking(1, "Team Meeting", 9, 10)

    def test_end_before_start_is_rejected(self):
        self.assertFalse(self.cal.add_booking(2, "Backwards", 15, 14))
    
    def test_same_start_and_end_is_rejected(self):
        self.assertFalse(self.cal.add_booking(2, "Same Time", 15, 15))
    
    def test_duplicate_id_is_rejected(self):
        self.assertFalse(self.cal.add_booking(1, "Duplicate ID", 16, 17))
    
    def test_overlap_is_rejected(self):
        self.assertFalse(self.cal.add_booking(2, "Overlap", 9.5, 10.5))
    
    def test_valid_booking_is_added(self):
        self.assertTrue(self.cal.add_booking(2, "Valid Booking", 10, 11))


if __name__ == "__main__":
    unittest.main()