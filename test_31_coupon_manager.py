"""Regression tests for 31.DesignACouponORDiscountManagerSystem (.py and .java).
Run: python test_31_coupon_manager.py
"""

import importlib.util
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

_py_path = Path(__file__).with_name("31.DesignACouponORDiscountManagerSystem.py")
_spec = importlib.util.spec_from_file_location("coupon_manager", _py_path)
coupon_module = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(coupon_module)

CouponManager = coupon_module.CouponManager
PercentageDiscount = coupon_module.PercentageDiscount
FlatDiscount = coupon_module.FlatDiscount


class CouponManagerPythonTests(unittest.TestCase):
    def setUp(self):
        self.mgr = CouponManager()

    def test_invalid_coupon_type_raises_and_preserves_collection(self):
        self.mgr.create_coupon("KEEP", "percent", 10, 3, 100, 5)
        original = self.mgr.coupons["KEEP"]

        for bad_type in ("bogo", "percentage", "", None):
            with self.subTest(bad_type=bad_type):
                with self.assertRaises(ValueError):
                    self.mgr.create_coupon("BAD", bad_type, 10, 3, 0, 5)
                with self.assertRaises(ValueError):
                    self.mgr.create_coupon("KEEP", bad_type, 10, 3, 0, 5)

        self.assertEqual(set(self.mgr.coupons.keys()), {"KEEP"})
        self.assertIs(self.mgr.coupons["KEEP"], original)

    def test_percent_negative_raises_and_preserves_collection(self):
        self.mgr.create_coupon("KEEP", "flat", 20, 3, 50, 5)
        original = self.mgr.coupons["KEEP"]

        with self.assertRaises(ValueError):
            self.mgr.create_coupon("NEG_PCT", "percent", -20, 3, 0, 5)
        with self.assertRaises(ValueError):
            self.mgr.create_coupon("KEEP", "percent", -20, 3, 0, 5)
        with self.assertRaises(ValueError):
            PercentageDiscount(-20)

        self.assertEqual(set(self.mgr.coupons.keys()), {"KEEP"})
        self.assertIs(self.mgr.coupons["KEEP"], original)

    def test_percent_over_100_raises_and_preserves_collection(self):
        self.mgr.create_coupon("KEEP", "flat", 20, 3, 50, 5)
        original = self.mgr.coupons["KEEP"]

        with self.assertRaises(ValueError):
            self.mgr.create_coupon("OVER_PCT", "percent", 150, 3, 0, 5)
        with self.assertRaises(ValueError):
            self.mgr.create_coupon("KEEP", "percent", 150, 3, 0, 5)
        with self.assertRaises(ValueError):
            PercentageDiscount(150)

        self.assertEqual(set(self.mgr.coupons.keys()), {"KEEP"})
        self.assertIs(self.mgr.coupons["KEEP"], original)

    def test_flat_negative_raises_and_preserves_collection(self):
        self.mgr.create_coupon("KEEP", "percent", 10, 3, 50, 5)
        original = self.mgr.coupons["KEEP"]

        with self.assertRaises(ValueError):
            self.mgr.create_coupon("NEG_FLAT", "flat", -50, 3, 0, 5)
        with self.assertRaises(ValueError):
            self.mgr.create_coupon("KEEP", "flat", -50, 3, 0, 5)
        with self.assertRaises(ValueError):
            FlatDiscount(-50)

        self.assertEqual(set(self.mgr.coupons.keys()), {"KEEP"})
        self.assertIs(self.mgr.coupons["KEEP"], original)

    def test_non_finite_values_raise(self):
        for bad_val in (float("nan"), float("inf"), float("-inf")):
            with self.assertRaises(ValueError):
                self.mgr.create_coupon("BAD_P", "percent", bad_val, 3, 0, 5)
            with self.assertRaises(ValueError):
                self.mgr.create_coupon("BAD_F", "flat", bad_val, 3, 0, 5)

    def test_percent_boundaries_0_and_100(self):
        self.mgr.create_coupon("ZERO", "percent", 0, 3, 0, 5)
        self.mgr.create_coupon("FULL", "percent", 100, 3, 0, 5)

        ok, msg, total = self.mgr.apply_coupon("ZERO", 200)
        self.assertTrue(ok)
        self.assertEqual(msg, "Apllied")
        self.assertEqual(total, 200)

        ok, msg, total = self.mgr.apply_coupon("FULL", 200)
        self.assertTrue(ok)
        self.assertEqual(msg, "Apllied")
        self.assertEqual(total, 0)

    def test_valid_percent_and_flat(self):
        self.mgr.create_coupon("DISC10", "percent", 10, 3, 100, 5)
        self.mgr.create_coupon("FLAT50", "flat", 50, 5, 200, 2)
        self.mgr.create_coupon("FLAT0", "flat", 0, 5, 0, 2)

        self.assertEqual(self.mgr.apply_coupon("DISC10", 150), (True, "Apllied", 135.0))
        self.assertEqual(self.mgr.apply_coupon("FLAT50", 220), (True, "Apllied", 170))
        self.assertEqual(self.mgr.apply_coupon("FLAT0", 100), (True, "Apllied", 100))

    def test_discounted_total_never_negative(self):
        self.mgr.create_coupon("BIGFLAT", "flat", 500, 3, 0, 5)
        self.assertEqual(self.mgr.apply_coupon("BIGFLAT", 100), (True, "Apllied", 0))

        self.mgr.create_coupon("NEG_TOTAL_PCT", "percent", 10, 3, -100, 5)
        self.assertEqual(self.mgr.apply_coupon("NEG_TOTAL_PCT", -50), (True, "Apllied", 0))
        self.assertEqual(PercentageDiscount(10).apply(-50), 0)


_JAVA_TEST_SOURCE = r"""
public class CouponManagerRegressionTest {
    private static void assertThrowsIAE(Runnable r, String label) {
        try {
            r.run();
            throw new AssertionError("Expected IllegalArgumentException for: " + label);
        } catch (IllegalArgumentException expected) {
            if (expected.getMessage() == null || expected.getMessage().isEmpty()) {
                throw new AssertionError("Missing error message for: " + label);
            }
        }
    }

    private static void assertTrue(boolean cond, String msg) {
        if (!cond) throw new AssertionError(msg);
    }

    public static void main(String[] args) {
        CouponManager mgr = CouponManager.getInstance();

        // Seed existing coupon to verify invalid creates never modify it
        mgr.createCoupon("DISC10", "percent", 10, 3, 100, 5);
        mgr.createCoupon("FLAT50", "flat", 50, 5, 200, 2);

        // Invalid coupon types (new ID and attempting to overwrite existing ID)
        assertThrowsIAE(() -> mgr.createCoupon("BAD_TYPE", "bogo", 10, 3, 0, 5), "invalid type bogo");
        assertThrowsIAE(() -> mgr.createCoupon("BAD_NULL", null, 10, 3, 0, 5), "null type");
        assertThrowsIAE(() -> mgr.createCoupon("DISC10", "invalid", 10, 3, 0, 5), "overwrite with invalid type");

        // Invalid percent: -20 and 150, plus NaN/Infinity
        assertThrowsIAE(() -> mgr.createCoupon("NEG_PCT", "percent", -20, 3, 0, 5), "percent -20");
        assertThrowsIAE(() -> mgr.createCoupon("DISC10", "percent", -20, 3, 0, 5), "overwrite percent -20");
        assertThrowsIAE(() -> mgr.createCoupon("OVER_PCT", "percent", 150, 3, 0, 5), "percent 150");
        assertThrowsIAE(() -> mgr.createCoupon("DISC10", "percent", 150, 3, 0, 5), "overwrite percent 150");
        assertThrowsIAE(() -> new PercentageDiscount(Double.NaN), "percent NaN");
        assertThrowsIAE(() -> new PercentageDiscount(Double.POSITIVE_INFINITY), "percent +Inf");

        // Invalid flat: -50, plus NaN/Infinity
        assertThrowsIAE(() -> mgr.createCoupon("NEG_FLAT", "flat", -50, 3, 0, 5), "flat -50");
        assertThrowsIAE(() -> mgr.createCoupon("FLAT50", "flat", -50, 3, 0, 5), "overwrite flat -50");
        assertThrowsIAE(() -> new FlatDiscount(Double.NaN), "flat NaN");
        assertThrowsIAE(() -> new FlatDiscount(Double.NEGATIVE_INFINITY), "flat -Inf");

        // Confirm none of the invalid coupons were stored
        assertTrue(!mgr.applyCoupon("BAD_TYPE", 100).success, "BAD_TYPE must not exist");
        assertTrue(!mgr.applyCoupon("NEG_PCT", 100).success, "NEG_PCT must not exist");
        assertTrue(!mgr.applyCoupon("OVER_PCT", 100).success, "OVER_PCT must not exist");
        assertTrue(!mgr.applyCoupon("NEG_FLAT", 100).success, "NEG_FLAT must not exist");

        // Valid percent and flat (also confirms existing coupons were preserved)
        Result r1 = mgr.applyCoupon("DISC10", 150);
        assertTrue(r1.success && "Applied".equals(r1.message) && Math.abs(r1.finalAmount - 135.0) < 1e-9,
                "Expected valid percent 135.0, got " + r1);

        Result r2 = mgr.applyCoupon("FLAT50", 220);
        assertTrue(r2.success && "Applied".equals(r2.message) && Math.abs(r2.finalAmount - 170.0) < 1e-9,
                "Expected valid flat 170.0, got " + r2);

        // Boundary 0% and 100%, and flat 0
        mgr.createCoupon("PCT0", "percent", 0, 3, 0, 5);
        mgr.createCoupon("PCT100", "percent", 100, 3, 0, 5);
        mgr.createCoupon("FLAT0", "flat", 0, 3, 0, 5);

        Result r0 = mgr.applyCoupon("PCT0", 200);
        assertTrue(r0.success && Math.abs(r0.finalAmount - 200.0) < 1e-9, "0% should keep 200.0, got " + r0);

        Result r100 = mgr.applyCoupon("PCT100", 200);
        assertTrue(r100.success && r100.finalAmount == 0.0, "100% should yield 0.0, got " + r100);

        Result rf0 = mgr.applyCoupon("FLAT0", 200);
        assertTrue(rf0.success && Math.abs(rf0.finalAmount - 200.0) < 1e-9, "flat 0 should keep 200.0, got " + rf0);

        // Final discounted total never negative
        mgr.createCoupon("BIGFLAT", "flat", 500, 3, 0, 5);
        Result rBig = mgr.applyCoupon("BIGFLAT", 100);
        assertTrue(rBig.success && rBig.finalAmount == 0.0, "flat > total must clamp to 0.0, got " + rBig);

        mgr.createCoupon("NEG_TOT", "percent", 10, 3, -100, 5);
        Result rNeg = mgr.applyCoupon("NEG_TOT", -50);
        assertTrue(rNeg.success && rNeg.finalAmount == 0.0, "negative total must clamp to 0.0, got " + rNeg);
        assertTrue(new PercentageDiscount(10).apply(-50) == 0.0, "PercentageDiscount must clamp to 0.0");

        System.out.println("JAVA_REGRESSION_TESTS_OK");
    }
}
"""


class CouponManagerJavaTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("javac") and shutil.which("java"), "JDK not available")
    def test_java_coupon_manager_regression(self):
        java_src = Path(__file__).with_name("31.DesignACouponORDiscountManagerSystem.java")
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            # File declares `public class Main`, so copy as Main.java for javac
            (tmp / "Main.java").write_text(java_src.read_text(encoding="utf-8"), encoding="utf-8")
            (tmp / "CouponManagerRegressionTest.java").write_text(_JAVA_TEST_SOURCE, encoding="utf-8")

            compile_res = subprocess.run(
                ["javac", "Main.java", "CouponManagerRegressionTest.java"],
                cwd=tmp,
                capture_output=True,
                text=True,
            )
            self.assertEqual(compile_res.returncode, 0, msg=compile_res.stderr)

            run_res = subprocess.run(
                ["java", "-cp", str(tmp), "CouponManagerRegressionTest"],
                cwd=tmp,
                capture_output=True,
                text=True,
            )
            self.assertEqual(run_res.returncode, 0, msg=run_res.stderr)
            self.assertIn("JAVA_REGRESSION_TESTS_OK", run_res.stdout)


if __name__ == "__main__":
    unittest.main()
