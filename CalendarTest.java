public class CalendarTest {
    static int failed = 0;

    static void check(String name, boolean actual, boolean expected) {
        if (actual == expected) {
            System.out.println("PASS: " + name);
        } else {
            System.out.println("FAIL: " + name);
            failed++;
        }
    }

    static CalendarScheduler newCalendar() {
        CalendarScheduler cal = new CalendarScheduler();
        cal.addBooking(1, "Team Meeting", 9, 10);
        return cal;
    }

    public static void main(String[] args) {
        check("end before start is rejected", newCalendar().addBooking(2, "Backwards", 15, 14), false);
        check("same starting and ending time is rejected", newCalendar().addBooking(2, "Same Time", 15, 15), false);
        check("duplicate booking id is rejected", newCalendar().addBooking(1, "Duplicate ID", 16, 17), false);
        check("overlapping booking is rejected", newCalendar().addBooking(2, "Overlap", 9.5, 10.5), false);
        check("valid booking is added", newCalendar().addBooking(2, "Valid Booking", 10, 11), true);    


        System.out.println(failed == 0 ? "ALL TESTS PASSED" : failed + " TEST(S) FAILED");
        if (failed > 0) System.exit(1);
    }
}