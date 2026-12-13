-- 1. User Authentication (Login Check)
SELECT User_ID, Password, Role_ID FROM USER WHERE Email = 'mahmoud.320230081@ejust.edu.eg';

-- 2. Get User Profile with Role Name
SELECT U.First_Name, U.Last_Name, U.Phone_Number, R.Role_Name
FROM USER U
JOIN ROLE R ON U.Role_ID = R.Role_ID
WHERE U.User_ID = 101;

-- 3. Landing Page: List Upcoming Featured Events
SELECT Event_ID, Event_Name, Event_Date, Poster_Image
FROM EVENT
WHERE Status = 'Upcoming' AND Event_Date >= CURRENT_DATE
ORDER BY Event_Date ASC
LIMIT 10;

-- 4. Event Search (By Name)
SELECT Event_ID, Event_Name, Description
FROM EVENT
WHERE Event_Name LIKE '%Tech%';

-- 5. Filter Events by Category
SELECT E.Event_Name, E.Event_Date
FROM EVENT E
JOIN CATEGORY C ON E.Category_ID = C.Category_ID
WHERE C.Category_Name = 'Music';

-- 6. Single Event Details
SELECT Event_Name, Description, Start_Time, End_Time, Venue_Type, Online_Link
FROM EVENT
WHERE Event_ID = 500;

-- 7. Get Venue Address for Physical Events
SELECT V.Venue_Name, V.Address, V.City
FROM VENUE V
JOIN ROOM R ON V.Venue_ID = R.Venue_ID
JOIN EVENT E ON R.Room_ID = (
SELECT Venue_ID FROM VENUE WHERE City = 'Elborg' LIMIT 1
)
WHERE E.Event_ID = 500;

-- 8. List All Speakers for an Event
SELECT S.First_Name, S.Last_Name, S.Bio, S.Speaker_ID
FROM SPEAKER S
JOIN EVENT_SPEAKER ES ON S.Speaker_ID = ES.Speaker_ID
WHERE ES.Event_ID = 500;

-- 9. Check Seat Availability
SELECT Type_Name, Price, (Quantity_Available - Quantity_Sold) AS Remaining_Seats
FROM SEAT_TYPE
WHERE Event_ID = 500;

-- 10. User Dashboard: "My Upcoming Bookings"
SELECT E.Event_Name, E.Event_Date, B.Booking_Date, B.Booking_Status
FROM BOOKING B
JOIN EVENT E ON B.Event_ID = E.Event_ID
WHERE B.User_ID = 101 AND E.Event_Date >= CURRENT_DATE;

-- 11. Event Sponsors Display
SELECT S.Sponsor_Name, S.Logo_Image, L.Name AS Level_Name
FROM SPONSORS S
JOIN SPONSOR_LEVEL L ON S.Sponsorship_Level_ID = L.Sponsorship_Level_ID
WHERE S.Event_ID = 500;

-- 12. Retrieve Event Materials
SELECT Material_Name, File_Type, Upload_Date
FROM EVENT_MATERIAL
WHERE Event_ID = 500;

-- 13. Validate Promo Code
SELECT Discount_Percentage, Usage_Limit, Times_Used
FROM PROMO_CODE
WHERE Code = 'SUMMER2024' AND Event_ID = 500 AND Status = 'Active';

-- 14. Check Ticket Validity
SELECT Status, Seat_Number
FROM TICKET
WHERE Ticket_No = 99998888 AND Event_ID = 500;

-- 15. Retrieve User Notifications
SELECT Subject, Message_Body, Sent_DateTime, Status
FROM NOTIFICATION
WHERE User_ID = 101
ORDER BY Sent_DateTime DESC;

-- 16. Pending Bookings (Cart Abandonment Check)
SELECT Booking_ID, Booking_Date, User_ID
FROM BOOKING
WHERE Payment_Status = 'Pending'
AND Booking_Date < NOW() - INTERVAL 15 MINUTE;

-- 17. Retrieve Available Seats for a Specific Row
SELECT Seat_Number, Price
FROM SEAT S
JOIN SEAT_TYPE ST ON S.Event_ID = ST.Event_ID AND S.Type_ID = ST.Type_ID
WHERE S.Event_ID = 500
AND S.Row_Number = 'A'
AND S.Status = 'Available';

-- 18. Invoice Data Generation
SELECT I.Invoice_No, I.Date, I.Total_Amount, U.First_Name, U.Last_Name, U.Email
FROM INVOICE I
JOIN PAYMENT P ON I.Payment_ID = P.Payment_ID
JOIN BOOKING B ON P.Booking_ID = B.Booking_ID
JOIN USER U ON B.User_ID = U.User_ID
WHERE I.Invoice_No = 'INV-2024-001';

-- 19. Organizer: View My Event Statistics
SELECT Event_ID, Event_Name, Status, Event_Date
FROM EVENT
WHERE Organizer_ID = 101
ORDER BY Event_Date DESC;

-- 20. Organizer: Download Attendee List
SELECT U.First_Name, U.Last_Name, U.Email, T.Ticket_No
FROM USER U
JOIN BOOKING B ON U.User_ID = B.User_ID
JOIN TICKET T ON B.Booking_ID = T.Booking_ID
WHERE B.Event_ID = 500 AND T.Status = 'Valid';

-- 21. Verify Payment Transaction
SELECT Payment_ID, Amount, Status, Booking_ID
FROM PAYMENT
WHERE Transaction_ID = 'TXN_12345ABC';

-- 22. List Pending Refunds
SELECT R.Refund_ID, R.Refund_Amount, P.Transaction_ID, U.Email
FROM REFUND R
JOIN PAYMENT P ON R.Payment_ID = P.Payment_ID
JOIN BOOKING B ON P.Booking_ID = B.Booking_ID
JOIN USER U ON B.User_ID = U.User_ID
WHERE R.Status = 'Pending';

-- 23. Bus Transportation Roster
SELECT BR.Seat_Number, U.First_Name, U.Last_Name, U.Phone_Number
FROM BUS_REGISTRATION BR
JOIN USER U ON BR.User_ID = U.User_ID
WHERE BR.Bus_ID = 10;

-- 24. Merchandise Catalog (Client View)
SELECT Item_Name, Unit_Price, Size_Options, Color_Options
FROM MERCHANDISE
WHERE Status = 'Available' AND Stock_Quantity > 0;

-- 25. User's Order History (Merch)
SELECT MO.Order_ID, MO.Order_Date, MO.Delivery_Status, MO.Total_Amount
FROM MERCH_ORDER MO
WHERE MO.User_ID = 101;

-- 26. Detailed Order Items
SELECT M.Item_Name, MOI.Quantity, MOI.Unit_Price
FROM MERCH_ORDER_ITEM MOI
JOIN MERCHANDISE M ON MOI.Merch_ID = M.Merch_ID
WHERE MOI.Order_ID = 55;

-- 27. Volunteer Task Assignment
SELECT E.Event_Name, V.Role, V.Assigned_Task, V.Check_In_Time
FROM VOLUNTEER V
JOIN EVENT E ON V.Event_ID = E.Event_ID
WHERE V.User_ID = 101 AND E.Event_Date = CURRENT_DATE;

-- 28. Event Comments Feed
SELECT U.First_Name, C.Comment_Text
FROM COMMENT C
JOIN USER U ON C.User_ID = U.User_ID
WHERE C.Event_ID = 500;

-- 29. Check Certificate Status
SELECT Certificate_ID, File_Link, Verification_Code
FROM CERTIFICATE
WHERE User_ID = 101 AND Event_ID = 500 AND Status = 'Issued';

-- 30. Operational Metric: Seats Sold Count
SELECT COUNT(Ticket_No) AS Seats_Sold
FROM TICKET
WHERE Event_ID = 500 AND Status = 'Valid';

-- 31. Sales Breakdown by Ticket Type (VIP vs. Regular)
SELECT
ST.Type_Name,
COUNT(T.Ticket_No) AS Tickets_Sold,
SUM(ST.Price) AS Revenue_Generated
FROM TICKET T
JOIN
SEAT S ON T.Seat_Event_ID = S.Event_ID AND T.Seat_Number = S.Seat_Number
JOIN
SEAT_TYPE ST ON S.Event_ID = ST.Event_ID AND S.Type_ID = ST.Type_ID
WHERE T.Event_ID = 500 AND T.Status = 'Valid'
GROUP BY ST.Type_Name;

-- 32. Daily Revenue Report
SELECT
DATE(Payment_Date) AS Report_Date,
SUM(Amount) AS Total_Daily_Revenue,
COUNT(Payment_ID) AS Transaction_Count
FROM PAYMENT
WHERE
DATE(Payment_Date) = '2023-11-01' AND Status = 'Successful'
GROUP BY Report_Date;

-- 33. Event Attendance Rate (Actual vs. Sold)
SELECT
E.Event_Name,
(SELECT COUNT(*) FROM TICKET WHERE Event_ID = E.Event_ID) AS Total_Tickets,
(SELECT COUNT(*) FROM ATTENDANCE WHERE Event_ID = E.Event_ID) AS Checked_In,
((SELECT COUNT(*) FROM ATTENDANCE WHERE Event_ID = E.Event_ID) * 100.0 /
(SELECT COUNT(*) FROM TICKET WHERE Event_ID = E.Event_ID)) AS Attendance_Percentage
FROM EVENT E
WHERE E.Event_ID = 500;

-- 34. Top 5 Most Active Users (by Booking Count)
SELECT
U.User_ID,U.First_Name,
COUNT(B.Booking_ID) AS Booking_Count
FROM USER U
JOIN
BOOKING B ON U.User_ID = B.User_ID
WHERE B.Payment_Status = 'Successful'
GROUP BY U.User_ID
ORDER BY Booking_Count DESC
LIMIT 5;

-- 35. Revenue by Event Category
SELECT
C.Category_Name,
SUM(B.Total_Amount) AS Category_Revenue
FROM CATEGORY C
JOIN
EVENT E ON C.Category_ID = E.Category_ID
JOIN
BOOKING B ON E.Event_ID = B.Event_ID
WHERE B.Payment_Status = 'Successful'
GROUP BY C.Category_Name;

-- 36. Volunteer Hours Report
SELECT
V.Event_ID,
SUM(V.Hours_Worked) AS Total_Volunteer_Hours,
COUNT(V.Volunteer_ID) AS Volunteer_Count
FROM VOLUNTEER V
GROUP BY V.Event_ID;

-- 37. Potential Revenue Loss (Failed/Cancelled Bookings)
SELECT
Booking_Status,
COUNT(Booking_ID) AS Count,
SUM(Total_Amount) AS Lost_Revenue
FROM BOOKING
WHERE
Booking_Status IN ('Cancelled', 'Failed')
GROUP BY Booking_Status;

-- 38. Speaker Workload Analysis
SELECT
S.First_Name,S.Last_Name,
COUNT(ES.Event_ID) AS Events_Count
FROM SPEAKER S
JOIN
EVENT_SPEAKER ES ON S.Speaker_ID = ES.Speaker_ID
GROUP BY S.Speaker_ID
HAVING COUNT(ES.Event_ID) > 3;

-- 39. Promo Code Usage Statistics
SELECT
Code,Times_Used,Discount_Percentage
FROM PROMO_CODE
ORDER BY Times_Used DESC;

-- 40. High Refund Events (Quality Control)
SELECT
E.Event_Name,
COUNT(R.Refund_ID) AS Total_Refunds,
SUM(R.Refund_Amount) AS Total_Refunded_Amount
FROM EVENT E
JOIN
BOOKING B ON E.Event_ID = B.Event_ID
JOIN
PAYMENT P ON B.Booking_ID = P.Booking_ID
JOIN
REFUND R ON P.Payment_ID = R.Payment_ID
GROUP BY E.Event_ID, E.Event_Name
ORDER BY Total_Refunded_Amount DESC;

-- 41. Average Merchandise Order Value (AOV)
SELECT
AVG(Total_Amount) AS Average_Order_Value,
MAX(Total_Amount) AS Max_Order_Value
FROM MERCH_ORDER
WHERE Payment_Status = 'Paid';

-- 42. Notification Failure Rate
SELECT
Delivery_Method,
SUM(CASE WHEN Status = 'Failed' THEN 1 ELSE 0 END) AS Failed_Count,
COUNT(*) AS Total_Sent,
(SUM(CASE WHEN Status = 'Failed' THEN 1 ELSE 0 END) / COUNT(*)) * 100 AS Failure_Rate
FROM NOTIFICATION
GROUP BY Delivery_Method;

-- 43. Bus Utilization (Capacity vs. Registered)
SELECT
B.Bus_ID,B.Capacity,
COUNT(BR.Registration_ID) AS Passengers,
(COUNT(BR.Registration_ID) / B.Capacity) * 100 AS Utilization_Pct
FROM BUS B
LEFT JOIN
BUS_REGISTRATION BR ON B.Bus_ID = BR.Bus_ID
GROUP BY B.Bus_ID;

-- 44. Monthly Booking Trends
SELECT
MONTH(Booking_Date) AS Month_Num,
COUNT(Booking_ID) AS Total_Bookings
FROM BOOKING
WHERE YEAR(Booking_Date) = 2023
GROUP BY MONTH(Booking_Date)
ORDER BY Month_Num;

-- 45. Top Sponsors by Event Coverage
SELECT
S.Sponsor_Name,
COUNT(DISTINCT S.Event_ID) AS Events_Sponsored
FROM SPONSORS S
GROUP BY S.Sponsor_Name
ORDER BY Events_Sponsored DESC;

-- 46. Most Discussed Events (Comment Volume)
SELECT
E.Event_Name,
COUNT(C.Comment_ID) AS Total_Comments
FROM EVENT E
JOIN
COMMENT C ON E.Event_ID = C.Event_ID
GROUP BY E.Event_Name
ORDER BY Total_Comments DESC
LIMIT 5;

-- 47. "Window Shoppers": Users who Liked but Didn't Book
SELECT
U.First_Name,U.Email,E.Event_Name
FROM EVENT_LIKE EL
JOIN
USER U ON EL.User_ID = U.User_ID
JOIN
EVENT E ON EL.Event_ID = E.Event_ID
LEFT JOIN
BOOKING B ON EL.User_ID = B.User_ID AND EL.Event_ID = B.Event_ID
WHERE B.Booking_ID IS NULL;

-- 48. Top Selling Merchandise Categories
SELECT
M.Category,
SUM(MOI.Total_Price) AS Total_Revenue
FROM MERCHANDISE M
JOIN
MERCH_ORDER_ITEM MOI ON M.Merch_ID = MOI.Merch_ID
JOIN
MERCH_ORDER MO ON MOI.Order_ID = MO.Order_ID
WHERE MO.Payment_Status = 'Paid'
GROUP BY M.Category
ORDER BY Total_Revenue DESC;

-- 49. Event Scheduling Conflicts
SELECT
E1.Event_Name AS Event_A,
E2.Event_Name AS Event_B,
E1.Event_Date,
E1.Location_Address
FROM EVENT E1
JOIN
EVENT E2 ON E1.Location_Address = E2.Location_Address
AND E1.Event_Date = E2.Event_Date
WHERE
E1.Event_ID < E2.Event_ID
AND E1.Venue_Type = 'Physical'
AND (
(E1.Start_Time < E2.End_Time) AND (E1.End_Time > E2.Start_Time)
);

-- 50. Average Rating per Event Category
SELECT
C.Category_Name,
AVG(F.Rating) AS Avg_Category_Rating
FROM CATEGORY C
JOIN
EVENT E ON C.Category_ID = E.Category_ID
JOIN
FEEDBACK F ON E.Event_ID = F.Event_ID
GROUP BY C.Category_Name;

-- 51. Identify "Super Fans"
SELECT
U.First_Name,U.Last_Name,
COUNT(A.Attendance_ID) AS Events_Attended
FROM USER U
JOIN
BOOKING B ON U.User_ID = B.User_ID
JOIN
TICKET T ON B.Booking_ID = T.Booking_ID
JOIN
ATTENDANCE A ON T.Event_ID = A.Event_ID AND T.Ticket_No = A.Ticket_No
GROUP BY U.User_ID
HAVING COUNT(A.Attendance_ID) > 5;

-- 52. Seat Map Heatmap
SELECT
S.Row_Number,
COUNT(T.Ticket_No) AS Seats_Sold
FROM TICKET T
JOIN
SEAT S ON T.Seat_Event_ID = S.Event_ID AND T.Seat_Number = S.Seat_Number
WHERE T.Status = 'Valid'
GROUP BY S.Row_Number
ORDER BY Seats_Sold DESC;

-- 53. Unpaid Merchandise Orders Report
SELECT
MO.Order_ID,U.Email,MO.Total_Amount,MO.Order_Date
FROM MERCH_ORDER MO
JOIN
USER U ON MO.User_ID = U.User_ID
WHERE
MO.Payment_Status IN ('Pending', 'Failed')
AND MO.Order_Date < NOW() - INTERVAL 1 DAY;

-- 54. Organizer Cancellation Rate
SELECT
U.First_Name,U.Last_Name,
COUNT(E.Event_ID) AS Total_Events,
SUM(CASE WHEN E.Status = 'Cancelled' THEN 1 ELSE 0 END) AS Cancelled_Events
FROM USER U
JOIN
EVENT E ON U.User_ID = E.Organizer_ID
GROUP BY U.User_ID
HAVING Cancelled_Events > 0;

-- 55. Certificate Eligibility Check
SELECT
U.User_ID,U.Email
FROM ATTENDANCE A
JOIN
TICKET T ON A.Event_ID = T.Event_ID AND A.Ticket_No = T.Ticket_No
JOIN
BOOKING B ON T.Booking_ID = B.Booking_ID
JOIN
USER U ON B.User_ID = U.User_ID
LEFT JOIN
CERTIFICATE C ON U.User_ID = C.User_ID AND C.Event_ID = A.Event_ID
WHERE
A.Event_ID = 500 AND C.Certificate_ID IS NULL;

-- 56. High-Value Refunds
SELECT
R.Refund_ID,R.Refund_Amount,R.Reason,U.Email
FROM REFUND R
JOIN
PAYMENT P ON R.Payment_ID = P.Payment_ID
JOIN
BOOKING B ON P.Booking_ID = B.Booking_ID
JOIN
USER U ON B.User_ID = U.User_ID
WHERE R.Refund_Amount > 200;

-- 57. Most Popular Payment Methods
SELECT
Payment_Method,
COUNT(Payment_ID) AS Usage_Count
FROM PAYMENT
WHERE Status = 'Successful'
GROUP BY Payment_Method;

-- 58. Top Rated Comments
SELECT
C.Comment_Text,
U.First_Name,
COUNT(CL.User_ID) AS Like_Count
FROM COMMENT C
JOIN
COMMENT_LIKE CL ON C.Comment_ID = CL.Comment_ID
JOIN
USER U ON C.User_ID = U.User_ID
GROUP BY C.Comment_ID
HAVING COUNT(CL.User_ID) >= 10;

-- 59. Event Material Engagement
SELECT
E.Event_Name,
COUNT(EM.Material_ID) AS Material_Count,
MAX(EM.Upload_Date) AS Last_Upload
FROM EVENT E
JOIN
EVENT_MATERIAL EM ON E.Event_ID = EM.Event_ID
GROUP BY E.Event_Name
ORDER BY Material_Count DESC;

-- 60. Late Arrivals Report
SELECT U.First_Name, U.Last_Name, A.Check_In_Date, E.Start_Time
FROM ATTENDANCE A
JOIN
EVENT E ON A.Event_ID = E.Event_ID
JOIN
TICKET T ON A.Ticket_No = T.Ticket_No AND A.Event_ID = T.Event_ID
JOIN
BOOKING B ON T.Booking_ID = B.Booking_ID
JOIN
USER U ON B.User_ID = U.User_ID
WHERE TIME(A.Check_In_Date) > E.Start_Time;

-- 61. Bulk Booking Analysis
SELECT B.Booking_ID, U.Email, B.Number_of_Tickets, B.Total_Amount
FROM BOOKING B
JOIN
USER U ON B.User_ID = U.User_ID
WHERE
B.Number_of_Tickets > 10
AND B.Payment_Status = 'Successful';

-- 62. Inventory Valuation (Unsold Merchandise)
SELECT
SUM(Unit_Price * Stock_Quantity) AS Total_Inventory_Value
FROM MERCHANDISE
WHERE Status = 'Available';

-- 63. Volunteer No-Show Report
SELECT V.Volunteer_ID, U.First_Name, U.Last_Name, E.Event_Name
FROM VOLUNTEER V
JOIN
USER U ON V.User_ID = U.User_ID
JOIN
EVENT E ON V.Event_ID = E.Event_ID
WHERE
V.Check_In_Time IS NULL
AND E.Event_Date < CURRENT_DATE;

-- 64. Online vs. Physical Revenue Comparison
SELECT
E.Venue_Type,
SUM(B.Total_Amount) AS Total_Revenue,
COUNT(B.Booking_ID) AS Total_Bookings
FROM EVENT E
JOIN
BOOKING B ON E.Event_ID = B.Event_ID
WHERE B.Payment_Status = 'Successful'
GROUP BY
E.Venue_Type;

-- 65. Identify Inactive Users
SELECT U.User_ID, U.Email
FROM USER U
LEFT JOIN
BOOKING B ON U.User_ID = B.User_ID
WHERE B.Booking_ID IS NULL;

-- 66. Most Frequent Refund Reasons
SELECT
Reason,
COUNT(Refund_ID) AS Frequency
FROM REFUND
WHERE Reason IS NOT NULL
GROUP BY Reason
ORDER BY Frequency DESC;

-- 67. User Lifetime Value (LTV)
SELECT
U.User_ID,
U.Email,
(COALESCE(Ticket_Spend.Amt, 0) + COALESCE(Merch_Spend.Amt, 0)) AS Total_LTV
FROM
USER U
LEFT JOIN
(SELECT User_ID, SUM(Total_Amount) as Amt FROM BOOKING WHERE Payment_Status='Successful' GROUP BY User_ID) AS Ticket_Spend
ON U.User_ID = Ticket_Spend.User_ID
LEFT JOIN
(SELECT User_ID, SUM(Total_Amount) as Amt FROM MERCH_ORDER WHERE Payment_Status='Paid' GROUP BY User_ID) AS Merch_Spend
ON U.User_ID = Merch_Spend.User_ID
ORDER BY
Total_LTV DESC
LIMIT 10;

-- 68. Events with Zero Feedback
SELECT E.Event_ID, E.Event_Name, E.Event_Date
FROM EVENT E
LEFT JOIN
FEEDBACK F ON E.Event_ID = F.Event_ID
WHERE
E.Status = 'Completed'
AND F.Event_ID IS NULL;

-- 69. Tax Collection Report
SELECT
YEAR(Date) AS Tax_Year,
SUM(Tax_Amount) AS Total_Tax_Collected
FROM INVOICE
GROUP BY YEAR(Date);

-- 70. Speaker Popularity by Attendance
SELECT
S.First_Name, S.Last_Name,
SUM(Att.Count) AS Total_Audience
FROM SPEAKER S
JOIN
EVENT_SPEAKER ES ON S.Speaker_ID = ES.Speaker_ID
JOIN
(SELECT Event_ID, COUNT(*) as Count FROM ATTENDANCE GROUP BY Event_ID) AS Att
ON ES.Event_ID = Att.Event_ID
GROUP BY S.Speaker_ID
ORDER BY Total_Audience DESC;

-- 71. Bus Driver Contact List for Tomorrow
SELECT
B.Driver_Name, B.Driver_PhoneNumber, E.Event_Name
FROM BUS B
JOIN
EVENT E ON B.Event_ID = E.Event_ID
WHERE
E.Event_Date = CURRENT_DATE + INTERVAL 1 DAY;

-- 72. Failed Payment Method Analysis
SELECT
Payment_Method,
COUNT(*) AS Total_Attempts,
SUM(CASE WHEN Status = 'Failed' THEN 1 ELSE 0 END) AS Failures
FROM PAYMENT
GROUP BY Payment_Method;

-- 73. User Interest vs. Actual Booking
SELECT
I.User_ID, I.Event_ID, I.Notes
FROM INTEREST I
LEFT JOIN
BOOKING B ON I.User_ID = B.User_ID AND I.Event_ID = B.Event_ID
WHERE B.Booking_ID IS NULL;

-- 74. Peak Booking Hours
SELECT
HOUR(Booking_Date) AS Hour_Of_Day,
COUNT(Booking_ID) AS Booking_Volume
FROM BOOKING
GROUP BY HOUR(Booking_Date)
ORDER BY Booking_Volume DESC;

-- 75. Sponsors for Cancelled Events
SELECT S.Sponsor_Name, S.Website_Link, E.Event_Name
FROM SPONSORS S
JOIN
EVENT E ON S.Event_ID = E.Event_ID
WHERE E.Status = 'Cancelled';

-- 76. User Role Distribution
SELECT
R.Role_Name,
COUNT(U.User_ID) AS User_Count
FROM ROLE R
JOIN
USER U ON R.Role_ID = U.Role_ID
GROUP BY R.Role_Name;

-- 77. Events Nearing Capacity
SELECT
E.Event_Name,
SUM(ST.Quantity_Available) AS Total_Seats,
SUM(ST.Quantity_Sold) AS Sold_Seats
FROM
EVENT E
JOIN
SEAT_TYPE ST ON E.Event_ID = ST.Event_ID
GROUP BY
E.Event_ID, E.Event_Name
HAVING
(SUM(ST.Quantity_Sold) / SUM(ST.Quantity_Available)) >= 0.90;

-- 78. User Double-Booking Conflict
SELECT
U.User_ID,
U.Email,
E1.Event_Name AS Event_1,
E2.Event_Name AS Event_2,
E1.Start_Time
FROM
BOOKING B1
JOIN
BOOKING B2 ON B1.User_ID = B2.User_ID
JOIN
EVENT E1 ON B1.Event_ID = E1.Event_ID
JOIN
EVENT E2 ON B2.Event_ID = E2.Event_ID
JOIN
USER U ON B1.User_ID = U.User_ID
WHERE
B1.Event_ID < B2.Event_ID
AND E1.Event_Date = E2.Event_Date
AND E1.Start_Time = E2.Start_Time
AND B1.Booking_Status = 'Confirmed'
AND B2.Booking_Status = 'Confirmed';

-- 79. "Cross-Selling" Opportunity
SELECT
M1.Item_Name AS Item_A,
M2.Item_Name AS Item_B,
COUNT(*) AS Times_Bought_Together
FROM
MERCH_ORDER_ITEM MOI1
JOIN
MERCH_ORDER_ITEM MOI2 ON MOI1.Order_ID = MOI2.Order_ID
JOIN
MERCHANDISE M1 ON MOI1.Merch_ID = M1.Merch_ID
JOIN
MERCHANDISE M2 ON MOI2.Merch_ID = M2.Merch_ID
WHERE
MOI1.Merch_ID < MOI2.Merch_ID
GROUP BY
M1.Item_Name, M2.Item_Name
ORDER BY
Times_Bought_Together DESC
LIMIT 5;

-- 80. Ticket Scanning Velocity
SELECT
E.Event_Name,
COUNT(A.Attendance_ID) AS Checkins_In_Hour
FROM ATTENDANCE A
JOIN
EVENT E ON A.Event_ID = E.Event_ID
WHERE
TIME(A.Check_In_Date) BETWEEN '18:00:00' AND '19:00:00'
GROUP BY E.Event_ID;

-- 81. Executive Dashboard: Net System Revenue
SELECT
(
(SELECT COALESCE(SUM(Total_Amount), 0) FROM BOOKING WHERE Payment_Status = 'Successful') +
(SELECT COALESCE(SUM(Total_Amount), 0) FROM MERCH_ORDER WHERE Payment_Status = 'Paid') -
(SELECT COALESCE(SUM(Refund_Amount), 0) FROM REFUND WHERE Status = 'Processed') -
(SELECT COALESCE(SUM(Refund_Amount), 0) FROM MERCH_REFUND WHERE Status = 'Approved')
) AS Net_System_Profit;
