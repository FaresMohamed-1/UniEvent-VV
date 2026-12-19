# Traceability matrix

Requirement to test to result to defect. See [defects.csv](../5-defects-and-regression/defects.csv).

An empty Defects cell means no defect was logged for that requirement. "Not run" in the baseline marks tests added after it.

| Requirement | Test cases | Baseline | After fixes | Defects |
|---|---|---|---|---|
| FR1.1 | TC-EM-01, TC-SY-02 | 2 pass | 2 pass |  |
| FR1.2 | TC-EM-02, TC-EM-03, TC-EM-04, TC-AU-01 | 4 fail | 4 fail | BR_InputChecks_Auth_019 |
| FR1.3 | TC-AU-02 | 1 fail | 1 pass | BR_Register_Auth_003 |
| FR2.1 | TC-PW-01, TC-PW-02, TC-PW-07, TC-PW-08, TC-PW-09, TC-PW-10 | 6 pass | 6 pass |  |
| FR2.2 | TC-PW-01, TC-PW-03, TC-PW-04, TC-PW-05, TC-PW-06 | 5 pass | 5 pass |  |
| FR2.3 | TC-EM-05, TC-EM-06 | 1 pass, 1 fail | 1 pass, 1 fail | BR_DuplicateEmail_Auth_020 |
| FR2.4 | TC-PW-11 | 1 fail | 1 fail | BR_Messages_Auth_027 |
| FR3.1 | TC-AU-03, TC-SY-02 | 2 pass | 2 pass |  |
| FR3.2 | TC-AU-04, TC-AU-05 | 2 pass | 2 pass |  |
| FR3.3 | TC-AU-06 | 1 pass | 1 pass |  |
| FR4.1 | TC-AU-07 | 1 pass | 1 pass |  |
| FR4.2 | TC-AU-08 | 1 pass | 1 pass |  |
| FR5.1 | TC-AU-09 | 1 pass | 1 pass |  |
| FR5.2 | TC-AU-10, TC-AU-11, TC-AU-12 | 1 fail, 2 inconclusive | 3 pass | BR_ChangePassword_Auth_017 |
| FR5.3 | TC-AU-13 | 1 fail | 1 pass |  |
| FR6.1 | TC-AU-14, TC-AU-15 | 1 pass, 1 fail | 1 pass, 1 fail | BR_ResetRules_Auth_018 |
| FR6.2 | TC-AU-16, TC-AU-17, TC-AU-18, TC-AU-19 | 4 pass | 4 pass |  |
| FR6.3 | TC-AU-20, TC-AU-21 | 2 fail | 2 pass | BR_ForgotPassword_Auth_004, BR_PasswordStorage_Auth_005 |
| FR7.1 | TC-EV-01 | 1 fail | 1 fail | BR_Trending_Discovery_031 |
| FR8.1 | TC-EV-02, TC-EV-03, TC-EV-04, TC-SY-01 | 3 pass, 1 fail | 3 pass, 1 fail | BR_Search_Discovery_028 |
| FR8.2 | TC-EV-05 | 1 pass | 1 pass |  |
| FR8.3 | TC-EV-06, TC-EV-07, TC-EV-08 | 2 pass, 1 fail | 2 pass, 1 fail | BR_Pagination_Discovery_029 |
| FR9.1 | TC-EV-09, TC-SY-01 | 2 pass | 2 pass |  |
| FR9.2 | TC-EV-10 | 1 pass | 1 pass |  |
| FR9.3 | TC-EV-11 | 1 fail | 1 fail | BR_MissingEvent_Discovery_030 |
| FR11.1 | TC-BK-07, TC-BK-08, AT-06 | 3 pass | 3 pass |  |
| FR11.2 | TC-BK-09 | 1 fail | 1 fail | BR_Roles_Booking_021 |
| FR11.3 | TC-BK-10, TC-BK-11, TC-BK-12, TC-BK-13 | 1 pass, 3 fail | 4 pass | BR_EventStatus_Booking_009 |
| FR12.1 | TC-BK-01, TC-BK-02, TC-BK-03, TC-BK-04, TC-BK-05, TC-BK-06, TC-WB-05, TC-WB-06 | 6 pass, 2 fail | 6 pass, 2 fail | BR_Quantity_Booking_032, BR_EmptySelection_Booking_033 |
| FR12.2 | TC-BK-14, TC-BK-15, TC-BK-16, TC-BK-17 | 1 pass, 3 fail | 4 pass | BR_SeatSelection_Booking_001 |
| FR12.3 | TC-BK-18, TC-WB-03, TC-WB-04, TC-WB-05 | 4 pass | 4 pass |  |
| FR13.1 | TC-CT-01 | 1 pass | 1 pass |  |
| FR13.2 | TC-CT-02, TC-PR-09 | 1 pass, 1 fail | 2 pass | BR_TwoPromos_Cart_013 |
| FR14.1 | TC-PR-01, TC-WB-01 | 2 pass | 2 pass |  |
| FR14.2 | TC-PR-05, TC-PR-06, TC-PR-07 | 2 pass, 1 fail | 3 pass | BR_ExpiryDay_Cart_023 |
| FR14.3 | TC-PR-02, TC-PR-03, TC-PR-04, TC-PR-08, TC-WB-02 | 4 pass, 1 fail | 5 pass | BR_ExpiredPromo_Cart_012 |
| FR14.4 | TC-PR-09, TC-PR-10 | 1 pass, 1 fail | 2 pass | BR_TwoPromos_Cart_013 |
| FR15.1 | TC-PY-01 | 1 pass | 1 pass |  |
| FR15.2 | TC-PY-02 | 1 pass | 1 pass |  |
| FR15.3 | TC-PY-03, TC-PY-04, TC-PY-05, TC-PY-06, TC-PY-07, TC-PY-08, TC-PY-09, TC-PY-10 | 1 pass, 7 fail | 8 pass | BR_CardFields_Payment_010 |
| FR15.4 | TC-PY-11 | 1 fail | 1 pass | BR_CardData_Payment_006 |
| FR16.1 | TC-BK-19, AT-06, TC-WB-01, TC-WB-07 | 4 pass | 4 pass |  |
| FR16.2 | TC-BK-20 | 1 pass | 1 pass |  |
| FR16.3 | TC-BK-21, TC-WB-01 | 2 pass | 2 pass |  |
| FR16.4 | TC-BK-22, TC-PY-12 | 1 pass, 1 not run | 2 pass | BR_AtomicPayment_Payment_011 |
| FR16.5 | TC-BK-23 | 1 fail | 1 fail | BR_DoubleSubmit_Booking_022 |
| FR17.1 | TC-TK-01, AT-06 | 2 pass | 2 pass | BR_QrImage_Ticketing_026 |
| FR17.2 | TC-TK-02, TC-TK-03 | 1 pass, 1 fail | 2 pass | BR_ViewTickets_Ticketing_002 |
| FR18.1 | AT-05, TC-CI-05 | 1 fail, 1 not run | 2 pass | BR_VerifyAccess_Ticketing_008 |
| FR18.2 | AT-01, TC-CI-01 | 1 fail, 1 not run | 2 pass | BR_CheckIn_Ticketing_007 |
| FR18.3 | AT-02, AT-03, AT-04, TC-CI-02, TC-CI-03, TC-CI-04 | 1 pass, 2 fail, 3 not run | 6 pass | BR_CheckIn_Ticketing_007 |
| FR19.1 | TC-DT-01, TC-DT-05, TC-ST-01, TC-SY-03, AT-07 | 4 pass, 1 fail | 5 pass |  |
| FR19.2 | TC-DT-02, TC-DT-05, TC-ST-08 | 3 pass | 3 pass |  |
| FR19.3 | TC-RF-01, TC-RF-02, TC-RF-03, TC-DT-03, TC-DT-05, TC-WB-08 | 5 pass, 1 fail | 5 pass, 1 fail | BR_ThreeDayRule_Refunds_024 |
| FR19.4 | TC-DT-04, TC-DT-05, TC-ST-04, TC-ST-07 | 2 pass, 2 fail | 2 pass, 2 fail | BR_OnePending_Refunds_025 |
| FR19.5 | TC-ST-02, TC-RF-04, TC-SY-03, AT-07, TC-ST-13 | 1 pass, 3 fail, 1 not run | 5 pass | BR_Approval_Refunds_014, BR_UnpaidRefund_Refunds_015 |
| FR19.6 | TC-ST-03 | 1 pass | 1 pass |  |
| FR19.7 | TC-ST-05, TC-ST-06, TC-ST-09, TC-ST-10, TC-ST-11, TC-ST-12, TC-RF-05, TC-ST-13 | 5 pass, 2 fail, 1 not run | 8 pass | BR_DecidedRequest_Refunds_016 |
