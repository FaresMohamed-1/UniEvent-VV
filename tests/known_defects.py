"""Tests that fail because of defects the team has left open (see docs/5-defects-and-regression/defects.csv).

They are marked as strict expected failures: the pipeline passes, the failures stay
visible as "xfail", and a test that starts passing fails the run until its line here
is removed.
"""
KNOWN_DEFECTS = {
    "tests/component/test_refund_request.py::test_days_before_event[3-True]": "BR_ThreeDayRule_Refunds_024",
    "tests/component/test_refund_request.py::test_request_already_pending": "BR_OnePending_Refunds_025",
    "tests/integration/test_refund_states.py::test_submit_refused[Pending]": "BR_OnePending_Refunds_025",
    "tests/component/test_whitebox.py::test_empty_selection_is_refused": "BR_EmptySelection_Booking_033",
    "tests/integration/test_authentication.py::test_reset_rejects_weak_password": "BR_ResetRules_Auth_018",
    "tests/integration/test_booking.py::test_quantity[two-False]": "BR_Quantity_Booking_032",
    "tests/integration/test_booking.py::test_only_students_book[2]": "BR_Roles_Booking_021",
    "tests/integration/test_booking.py::test_only_students_book[1]": "BR_Roles_Booking_021",
    "tests/integration/test_booking.py::test_double_submission": "BR_DoubleSubmit_Booking_022",
    "tests/integration/test_events.py::test_landing_shows_only_future_upcoming_events": "BR_Trending_Discovery_031",
    "tests/integration/test_events.py::test_search_by_description": "BR_Search_Discovery_028",
    "tests/integration/test_events.py::test_pagination[16-3-0]": "BR_Pagination_Discovery_029",
    "tests/integration/test_events.py::test_missing_event": "BR_MissingEvent_Discovery_030",
    "tests/integration/test_registration.py::test_weak_password_shows_only_its_own_reason": "BR_Messages_Auth_027",
    "tests/integration/test_registration.py::test_email_format[new.user.test.local-False]": "BR_InputChecks_Auth_019",
    "tests/integration/test_registration.py::test_email_format[new.user@-False]": "BR_InputChecks_Auth_019",
    "tests/integration/test_registration.py::test_email_format[-False]": "BR_InputChecks_Auth_019",
    "tests/integration/test_registration.py::test_duplicate_email[STUDENT@TEST.LOCAL]": "BR_DuplicateEmail_Auth_020",
    "tests/integration/test_registration.py::test_empty_names": "BR_InputChecks_Auth_019",
}
