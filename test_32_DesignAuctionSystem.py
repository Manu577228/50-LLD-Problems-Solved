import importlib.util
import os
import threading
import time
import unittest


def load_auction_module():
    module_path = os.path.join(os.path.dirname(__file__), "32.DesignAuctionSystem.py")
    spec = importlib.util.spec_from_file_location("design_auction_system", module_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


auction_mod = load_auction_module()
AuctionManager = auction_mod.AuctionManager


class TestAuctionSystem(unittest.TestCase):
    def setUp(self):
        # Reset singleton state between tests
        AuctionManager._AuctionManager__instance = None
        self.manager = AuctionManager()

    def test_end_auction_while_active_with_bid(self):
        self.manager.create_auction("A_ACTIVE_1", "Laptop", 500, 60)
        self.assertEqual(
            self.manager.place_bid("A_ACTIVE_1", "Alice", 550),
            "Bid accepted: Alice -> 550.",
        )
        self.assertEqual(
            self.manager.end_auction("A_ACTIVE_1"),
            "Auction is still active.",
        )

    def test_end_auction_while_active_no_bids(self):
        self.manager.create_auction("A_ACTIVE_2", "Phone", 200, 60)
        self.assertEqual(
            self.manager.end_auction("A_ACTIVE_2"),
            "Auction is still active.",
        )

    def test_end_auction_after_expiry_with_bids(self):
        self.manager.create_auction("A_EXP_1", "Laptop", 500, 0.2)
        self.manager.place_bid("A_EXP_1", "Alice", 550)
        self.manager.place_bid("A_EXP_1", "Bob", 600)
        time.sleep(0.25)
        self.assertEqual(
            self.manager.end_auction("A_EXP_1"),
            "Winner: Bob with bid 600",
        )

    def test_end_auction_after_expiry_no_bids(self):
        self.manager.create_auction("A_EXP_2", "Tablet", 300, 0.2)
        time.sleep(0.25)
        self.assertEqual(
            self.manager.end_auction("A_EXP_2"),
            "No bids placed. Auction ended with no winner.",
        )

    def test_end_auction_not_found(self):
        self.assertEqual(
            self.manager.end_auction("NON_EXISTENT"),
            "Auction not found.",
        )

    def test_concurrent_bidding_and_end_auction(self):
        self.manager.create_auction("A_CONC", "Watch", 100, 0.4)
        errors = []
        end_results = []
        lock = threading.Lock()

        def bidder(user, amount):
            try:
                self.manager.place_bid("A_CONC", user, amount)
            except Exception as exc:
                with lock:
                    errors.append(exc)

        def early_ender():
            try:
                res = self.manager.end_auction("A_CONC")
                with lock:
                    end_results.append(res)
            except Exception as exc:
                with lock:
                    errors.append(exc)

        threads = []
        for i in range(20):
            threads.append(threading.Thread(target=bidder, args=(f"User{i}", 101 + i)))
            if i % 4 == 0:
                threads.append(threading.Thread(target=early_ender))

        for t in threads:
            t.start()
        for t in threads:
            t.join()

        self.assertEqual(errors, [])
        for res in end_results:
            self.assertEqual(res, "Auction is still active.")

        time.sleep(0.45)
        self.assertEqual(
            self.manager.end_auction("A_CONC"),
            "Winner: User19 with bid 120",
        )


if __name__ == "__main__":
    unittest.main()
