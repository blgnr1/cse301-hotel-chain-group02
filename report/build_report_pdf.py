"""
CSE 301 Database Management - Fall 2026 - Group02
Generate Group02_Part2_Report.pdf from HTML + Real Screenshots using Headless Chrome
"""
import os
import subprocess

BASE = r"c:\Users\kerem\Desktop\bos\Group02_Part2"
IMG  = os.path.join(BASE, "screenshots").replace("\\", "/")
HTML_PATH = os.path.join(BASE, "report", "Group02_Part2_Report.html")
PDF_PATH  = os.path.join(BASE, "Group02_Part2_Report.pdf")
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

html_doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Group02 - CSE 301 Project Part 2 Report</title>
<style>
@page {{
    size: A4;
    margin: 18mm 16mm 18mm 16mm;
}}
body {{
    font-family: "Segoe UI", Calibri, Arial, sans-serif;
    font-size: 10.2pt;
    line-height: 1.48;
    color: #111827;
    margin: 0;
}}
.doc-header {{
    border-bottom: 2px solid #0f172a;
    padding-bottom: 10px;
    margin-bottom: 14px;
}}
.doc-header h1 {{
    font-size: 17pt;
    margin: 0 0 4px 0;
    color: #0f172a;
}}
.doc-header .sub {{
    font-size: 11pt;
    color: #334155;
    font-weight: 600;
}}
.meta {{ font-size: 9.5pt; color: #475569; margin-top: 4px; }}
h2 {{
    font-size: 13pt;
    color: #0f172a;
    border-bottom: 1px solid #cbd5e1;
    padding-bottom: 3px;
    margin-top: 18px;
    margin-bottom: 8px;
    page-break-after: avoid;
}}
h3 {{
    font-size: 10.8pt;
    color: #1e3a8a;
    margin-top: 12px;
    margin-bottom: 5px;
    page-break-after: avoid;
}}
p {{ margin: 0 0 8px 0; text-align: justify; }}
ul {{ margin: 4px 0 10px 20px; padding: 0; }}
li {{ margin-bottom: 4px; }}
code {{
    font-family: Consolas, "Courier New", monospace;
    font-size: 9pt;
    background: #f1f5f9;
    padding: 1px 4px;
    border-radius: 3px;
}}
.contrib-box {{
    background: #f8fafc;
    border-left: 3px solid #2563eb;
    padding: 6px 10px;
    font-size: 9pt;
    color: #334155;
    margin: 8px 0 12px 0;
}}
table {{
    width: 100%;
    border-collapse: collapse;
    margin: 8px 0 14px 0;
    font-size: 9pt;
    page-break-inside: avoid;
}}
th, td {{
    border: 1px solid #cbd5e1;
    padding: 5px 7px;
    text-align: left;
    vertical-align: top;
}}
th {{
    background: #e2e8f0;
    color: #0f172a;
    font-weight: 700;
}}
.table-caption {{
    font-size: 9.2pt;
    font-weight: 700;
    color: #1e293b;
    margin: 8px 0 4px 0;
    page-break-after: avoid;
}}
.figure {{
    margin: 10px 0 14px 0;
    text-align: center;
    page-break-inside: avoid;
}}
.figure img {{
    max-width: 100%;
    max-height: 360px;
    border: 1px solid #94a3b8;
    border-radius: 4px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.12);
}}
.figure-caption {{
    font-size: 9pt;
    font-weight: 600;
    color: #334155;
    margin-top: 5px;
}}
.page-break {{ page-break-before: always; }}
</style>
</head>
<body>

<div class="doc-header">
    <h1>CSE 301 Database Management &mdash; Fall 2026</h1>
    <div class="sub">Project Part 2 Final Report: Hotel Chain Reservation System</div>
    <div class="meta"><strong>Group ID:</strong> Group02 &nbsp;|&nbsp; <strong>Submission Date:</strong> December 2026</div>
</div>

<p>This final report documents Part 2 (implementation, stored procedures, triggers, real-environment execution proofs, complex query analysis, and data-traffic efficiency study) of the CSE 301 Database Management project for Group02 [1], [2]. The members of Group02 are listed in Table 1.</p>

<div class="table-caption">Table 1: Group02 members and student numbers.</div>
<table>
    <thead><tr><th>Name Surname</th><th>Student No</th><th>Primary Responsibilities in Part 2</th></tr></thead>
    <tbody>
        <tr><td>Emre Ayan</td><td>230610049</td><td>Stored procedures (authentication, room search, reservation creation) and Docker setup</td></tr>
        <tr><td>D&uuml;ha Tutal</td><td>230610012</td><td>Database triggers, transactional check-in/check-out procedures, and DB verification</td></tr>
        <tr><td>Kerem Bilginer</td><td>230610014</td><td>PHP/PDO application layer, session &amp; RBAC architecture, and UI implementation</td></tr>
        <tr><td>Emirhan &Ccedil;oban</td><td>230610001</td><td>Complex JOIN + GROUP BY analytics query, admin reporting page, and efficiency study</td></tr>
        <tr><td>Kardelen Bayraktar</td><td>230610053</td><td>End-to-end testing, real-environment screenshot verification, and final report editing</td></tr>
    </tbody>
</table>

<h2>1. Runtime Environment &amp; Application Architecture</h2>
<p>The Hotel Chain Reservation System is implemented as a multi-page PHP/MySQL web application backed by the 14-table relational database <code>hotel_chain_db</code> designed in Part 1. To guarantee reproducible execution across machines, the entire stack is containerized using Docker Compose. Table 2 summarizes the exact runtime environment used to build, execute, and verify the system.</p>

<div class="table-caption">Table 2: Runtime environment specifications.</div>
<table>
    <thead><tr><th>Component</th><th>Version / Specification</th><th>Role in System</th></tr></thead>
    <tbody>
        <tr><td>Database Server</td><td>MariaDB 10.11 (InnoDB, <code>utf8mb4_unicode_ci</code>)</td><td>Hosts <code>hotel_chain_db</code> (14 tables, 22 stored procedures, 5 triggers)</td></tr>
        <tr><td>Web Server &amp; Runtime</td><td>PHP 8.2 with Apache 2.4 (<code>pdo_mysql</code>, <code>mysqli</code>)</td><td>Serves multi-page web UI and invokes stored procedures via PDO</td></tr>
        <tr><td>Containerization</td><td>Docker 29.9.3 &amp; Docker Compose v5.7.1</td><td>Orchestrates <code>group02_hotel_db</code> (port 3307) and <code>group02_hotel_web</code> (port 8085)</td></tr>
        <tr><td>Authentication &amp; Sessions</td><td>PHP Native Sessions + <code>password_verify()</code> (bcrypt)</td><td>Tracks <code>user_id</code>, <code>role</code>, <code>login_time</code>, <code>last_activity</code>, and <code>page_views</code></td></tr>
    </tbody>
</table>

<p>Every database interaction in the PHP application is routed through a centralized helper <code>call_sp()</code> in <code>app/includes/db.php</code>, which executes parameterized <code>CALL sp_...(...)</code> statements using PDO prepared statements. No raw <code>SELECT</code>, <code>INSERT</code>, <code>UPDATE</code>, or <code>DELETE</code> queries are embedded in PHP pages. Upon startup, Docker automatically initializes <code>01_Group02_Part1_HotelChainDB.sql</code> followed by <code>02_Group02_Part2_Procedures_Triggers.sql</code>. As shown in Figure 1, querying <code>information_schema</code> on the live MariaDB container confirms that all 14 tables, 22 stored procedures, and 5 triggers are active with zero errors.</p>

<div class="figure">
    <img src="file:///{IMG}/01_db_verification.png" alt="Database Verification">
    <div class="figure-caption">Figure 1: Live MariaDB 10.11 verification of the 14 tables, 22 stored procedures, and 5 triggers in <code>hotel_chain_db</code>.</div>
</div>

<p>Role-based access control (RBAC) enforces distinct permissions for the three user roles: <strong>Admin</strong> (<code>Staff.role = 'admin'</code>), <strong>Receptionist</strong> (<code>Staff.role = 'receptionist'</code>), and <strong>Guest</strong> (<code>Guest</code> table). Figure 2 shows the live login page (<code>login.php</code>) supporting both staff and guest authentication against bcrypt hashes, and Figure 3 shows the authenticated Guest dashboard (<code>index.php</code>) displaying active session metadata (role, page view counter, and last activity timestamp) alongside paginated hotel listings retrieved via <code>sp_list_hotels</code>.</p>

<div class="figure">
    <img src="file:///{IMG}/02_ui_login.png" alt="Login Page">
    <div class="figure-caption">Figure 2: Live login interface (<code>login.php</code>) supporting Staff (Admin/Receptionist) and Guest authentication.</div>
</div>

<div class="figure">
    <img src="file:///{IMG}/03_ui_guest_dashboard.png" alt="Guest Dashboard">
    <div class="figure-caption">Figure 3: Authenticated Guest dashboard (<code>index.php</code>) showing session activity tracking and paginated hotel data.</div>
</div>

<div class="contrib-box"><strong>Section 1 Participation:</strong> Emre Ayan 20%, D&uuml;ha Tutal 20%, Kerem Bilginer 20%, Emirhan &Ccedil;oban 20%, Kardelen Bayraktar 20%.</div>

<h2 class="page-break">2. Stored Procedures and Triggers Overview</h2>
<p>The project specification requires at least 15 queries (all called via stored procedures), at least 7 queries with JOINs combining 3 or more tables, and at least 3 triggers [1]. Group02 implemented <strong>22 stored procedures</strong> (9 of which perform 3-to-6-table JOINs) and <strong>5 triggers</strong>. Table 3 summarizes the stored procedures and triggers implemented in <code>02_Group02_Part2_Procedures_Triggers.sql</code>.</p>

<div class="table-caption">Table 3: Summary of implemented Stored Procedures (22) and Triggers (5).</div>
<table>
    <thead><tr><th>Category / Name</th><th>Tables Joined / Target</th><th>Database Purpose</th></tr></thead>
    <tbody>
        <tr><td><code>sp_login_staff</code> / <code>sp_login_guest</code></td><td>3 tables (Staff-Dept-Hotel) / Guest</td><td>Authenticate staff and guests; load hotel/department session context</td></tr>
        <tr><td><code>sp_register_guest</code></td><td>Guest</td><td>Insert new guest account with bcrypt password hash</td></tr>
        <tr><td><code>sp_list_hotels</code></td><td>Hotel</td><td>Column-projected, city-filtered, paginated hotel directory</td></tr>
        <tr><td><code>sp_search_available_rooms</code></td><td>5 tables (Room-Hotel-RoomType-RTA-Amenity)</td><td>Find non-overlapping available rooms by hotel, dates, and capacity</td></tr>
        <tr><td><code>sp_create_reservation</code></td><td>Reservation, Reservation_Room</td><td>Transactional booking; fires overlap check &amp; total_amount triggers</td></tr>
        <tr><td><code>sp_get_guest_reservations</code></td><td>6 tables (Res-RR-Room-Hotel-RT-Pay-Rev)</td><td>Guest's own reservations with rooms, paid total, balance, review</td></tr>
        <tr><td><code>sp_get_all_reservations</code></td><td>6 tables (Res-Guest-RR-Room-Hotel-Staff-Pay)</td><td>Receptionist/Admin filtered &amp; paginated reservation management</td></tr>
        <tr><td><code>sp_get_reservation_detail</code></td><td>5 tables (Res-Guest-RR-Room-Hotel-RT)</td><td>Detailed reservation header and real-time remaining balance</td></tr>
        <tr><td><code>sp_get_hotel_services</code> / <code>sp_order_service</code></td><td>Service / Reservation_Service</td><td>List hotel services; order service (fires total_amount trigger)</td></tr>
        <tr><td><code>sp_get_reservation_services</code></td><td>3 tables (RS-Service-Hotel)</td><td>List ordered extra services and line totals for a reservation</td></tr>
        <tr><td><code>sp_checkin_reservation</code> / <code>sp_checkout_reservation</code></td><td>Reservation, Reservation_Room, Room</td><td>Transactional status transitions for both reservation and room</td></tr>
        <tr><td><code>sp_cancel_reservation</code></td><td>Reservation</td><td>Cancel a confirmed reservation</td></tr>
        <tr><td><code>sp_record_payment</code> / <code>sp_get_reservation_payments</code></td><td>Payment, Reservation</td><td>Record payment (fires overpayment trigger) and list payment history</td></tr>
        <tr><td><code>sp_submit_review</code> / <code>sp_get_hotel_reviews</code></td><td>Review / 6 tables (Rev-Res-Guest-RR-Room-Hotel)</td><td>Submit review (fires completed-only trigger) and list hotel reviews</td></tr>
        <tr><td><code>sp_report_hotel_performance</code></td><td>6 tables + GROUP BY + HAVING</td><td>Complex hotel occupancy, revenue, collection, and rating analytics</td></tr>
        <tr><td><code>sp_admin_add_hotel</code> / <code>sp_admin_add_service</code></td><td>Hotel / Service</td><td>Admin CRUD operations for hotels and hotel-specific paid services</td></tr>
        <tr><td><code>trg_before_insert_reservation_room</code></td><td>BEFORE INSERT ON Reservation_Room</td><td>Blocks overlapping room bookings for non-cancelled reservations</td></tr>
        <tr><td><code>trg_after_insert_reservation_room</code></td><td>AFTER INSERT ON Reservation_Room</td><td>Adds <code>DATEDIFF(check_out, check_in) * base_price</code> to <code>total_amount</code></td></tr>
        <tr><td><code>trg_after_insert_reservation_service</code></td><td>AFTER INSERT ON Reservation_Service</td><td>Adds <code>Service.price * quantity</code> to <code>Reservation.total_amount</code></td></tr>
        <tr><td><code>trg_before_insert_payment</code></td><td>BEFORE INSERT ON Payment</td><td>Blocks payments on cancelled stays or exceeding remaining balance</td></tr>
        <tr><td><code>trg_before_insert_review</code></td><td>BEFORE INSERT ON Review</td><td>Enforces that reviews can only be written for <code>completed</code> stays</td></tr>
    </tbody>
</table>

<div class="contrib-box"><strong>Section 2 Participation:</strong> Emre Ayan 20%, D&uuml;ha Tutal 20%, Kerem Bilginer 20%, Emirhan &Ccedil;oban 20%, Kardelen Bayraktar 20%.</div>

<h2>3. Real-Environment Proof of 5 Database-Modifying Functions</h2>
<p>To verify that database modifications occur reliably in the live system, we executed five core state-changing workflows end-to-end through the PHP web interface and captured both the live browser output and the corresponding MariaDB <code>BEFORE</code> and <code>AFTER</code> table states.</p>

<h3>3.1 Function 1: Creating a Reservation &amp; Trigger-Calculated Billing</h3>
<p>When a logged-in guest (<code>mehmetkorkmaz1</code>) searches available rooms for Harbor Grand Istanbul (2026-12-20 to 2026-12-23, 3 nights) and clicks <em>Book</em> on Room #3, <code>rooms.php</code> invokes <code>sp_create_reservation(1, NULL, 3, '2026-12-20', '2026-12-23')</code>. Inside an explicit SQL transaction, the procedure inserts a row into <code>Reservation</code> with initial <code>total_amount = 0.00</code> and <code>staff_id = NULL</code> (online booking), then inserts <code>(1201, 3)</code> into <code>Reservation_Room</code>. This second insert fires <code>trg_before_insert_reservation_room</code> (verifying no date overlap exists) followed by <code>trg_after_insert_reservation_room</code>, which automatically computes <code>3 nights &times; base_price</code> and updates <code>Reservation.total_amount</code>. Figure 4 shows the live UI confirmation, and Figure 5 proves the database change from 1,200 to 1,201 reservations with the trigger-populated <code>total_amount</code>.</p>

<div class="figure">
    <img src="file:///{IMG}/04_f1_ui_create_reservation.png" alt="Function 1 UI">
    <div class="figure-caption">Figure 4: Live UI confirmation after creating Reservation #1201 via <code>sp_create_reservation</code>.</div>
</div>
<div class="figure">
    <img src="file:///{IMG}/05_f1_db_create_reservation.png" alt="Function 1 DB">
    <div class="figure-caption">Figure 5: Live MariaDB BEFORE/AFTER proof of Reservation #1201 insertion and automatic <code>total_amount</code> calculation.</div>
</div>

<h3 class="page-break">3.2 Function 2: Ordering Extra Services &amp; Automatic Total Update</h3>
<p>On <code>reservation_detail.php?id=1201</code>, the guest orders 2 units of a hotel-specific paid service. The PHP handler calls <code>sp_order_service</code>, which inserts a composite-key row into <code>Reservation_Service(reservation_id, service_id, quantity, order_date)</code>. Immediately upon insertion, <code>trg_after_insert_reservation_service</code> looks up <code>Service.price</code> and atomically increments <code>Reservation.total_amount</code> by <code>price &times; quantity</code>. Figure 6 displays the updated web interface showing the newly ordered service and updated billing summary, while Figure 7 provides the MariaDB proof comparing <code>Reservation.total_amount</code> before and after the trigger execution.</p>

<div class="figure">
    <img src="file:///{IMG}/06_f2_ui_order_service.png" alt="Function 2 UI">
    <div class="figure-caption">Figure 6: Live UI after ordering an extra service on Reservation #1201 via <code>sp_order_service</code>.</div>
</div>
<div class="figure">
    <img src="file:///{IMG}/07_f2_db_order_service.png" alt="Function 2 DB">
    <div class="figure-caption">Figure 7: Live MariaDB BEFORE/AFTER proof of <code>Reservation_Service</code> insertion and trigger-updated <code>total_amount</code>.</div>
</div>

<h3>3.3 Function 3: Transactional Check-In &amp; Check-Out Operations</h3>
<p>Only authenticated staff (Receptionist <code>emma.brown1</code> or Admin) can perform check-in and check-out. Clicking <em>Perform Check-In</em> calls <code>sp_checkin_reservation(1201, 1)</code>, which executes a two-table transaction: updating <code>Reservation.status</code> from <code>confirmed</code> to <code>checked_in</code>, recording <code>staff_id = 1</code> (fulfilling the <em>Handles</em> relationship), and updating the booked <code>Room.status</code> from <code>available</code> to <code>occupied</code>. Subsequently, <em>Perform Check-Out</em> calls <code>sp_checkout_reservation(1201, 1)</code>, transitioning <code>Reservation.status</code> to <code>completed</code> and releasing <code>Room.status</code> back to <code>available</code>. Figure 8 shows the Receptionist UI immediately after check-in, and Figure 9 documents all three database states (before check-in, after check-in, and after check-out).</p>

<div class="figure">
    <img src="file:///{IMG}/08_f3_ui_checkin.png" alt="Function 3 UI">
    <div class="figure-caption">Figure 8: Live Receptionist UI confirming Check-In for Reservation #1201 (<code>sp_checkin_reservation</code>).</div>
</div>
<div class="figure">
    <img src="file:///{IMG}/09_f3_db_checkin_checkout.png" alt="Function 3 DB">
    <div class="figure-caption">Figure 9: Live MariaDB proof of transactional state changes across <code>Reservation</code> and <code>Room</code> during Check-In and Check-Out.</div>
</div>

<h3 class="page-break">3.4 Function 4: Recording Payments &amp; Overpayment Prevention</h3>
<p>When the receptionist records a full credit card payment for Reservation #1201, <code>sp_record_payment</code> inserts a new row into <code>Payment</code>. Before insertion, <code>trg_before_insert_payment</code> verifies that the reservation is not cancelled and that <code>SUM(existing payments) + NEW.amount &lt;= Reservation.total_amount</code>, preventing financial inconsistency at the database engine level. Figure 10 shows the live payment confirmation and zero remaining balance in the UI, and Figure 11 verifies the inserted <code>Payment</code> tuple and balance settlement in MariaDB.</p>

<div class="figure">
    <img src="file:///{IMG}/10_f4_ui_payment.png" alt="Function 4 UI">
    <div class="figure-caption">Figure 10: Live UI after recording credit card payment for Reservation #1201 (<code>sp_record_payment</code>).</div>
</div>
<div class="figure">
    <img src="file:///{IMG}/11_f4_db_payment.png" alt="Function 4 DB">
    <div class="figure-caption">Figure 11: Live MariaDB BEFORE/AFTER proof of <code>Payment</code> insertion and zero remaining balance.</div>
</div>

<h3>3.5 Function 5: Submitting a Stay Review (1-1 &amp; Completed Enforcement)</h3>
<p>Because Reservation #1201 is now <code>completed</code>, the guest is permitted to submit a 5-star review. Calling <code>sp_submit_review</code> inserts into <code>Review</code>, firing <code>trg_before_insert_review</code> (which would reject any non-completed reservation with <code>SQLSTATE '45000'</code>). Additionally, the <code>uq_review_reservation</code> UNIQUE constraint enforces the 1-1 <em>Gets</em> relationship so a reservation can never receive more than one review. Figure 12 shows the live review submission confirmation, and Figure 13 confirms the new <code>Review</code> row in MariaDB.</p>

<div class="figure">
    <img src="file:///{IMG}/12_f5_ui_review.png" alt="Function 5 UI">
    <div class="figure-caption">Figure 12: Live Guest UI confirming 5-star review submission for completed Reservation #1201.</div>
</div>
<div class="figure">
    <img src="file:///{IMG}/13_f5_db_review.png" alt="Function 5 DB">
    <div class="figure-caption">Figure 13: Live MariaDB BEFORE/AFTER proof of <code>Review</code> insertion enforced by trigger and UNIQUE constraint.</div>
</div>

<div class="contrib-box"><strong>Section 3 Participation:</strong> Emre Ayan 20%, D&uuml;ha Tutal 20%, Kerem Bilginer 20%, Emirhan &Ccedil;oban 20%, Kardelen Bayraktar 20%.</div>

<h2 class="page-break">4. Complex Multi-Table JOIN &amp; GROUP BY Query Analysis</h2>
<p>To satisfy the requirement for a complex analytical query combining multiple <code>JOIN</code>s and <code>GROUP BY</code> aggregation, we implemented <code>sp_report_hotel_performance(p_min_star, p_limit, p_offset)</code> for the Admin role (<code>admin_reports.php</code>). This stored procedure joins <strong>6 tables</strong> (<code>Hotel</code>, <code>Room</code>, <code>Reservation_Room</code>, <code>Reservation</code>, <code>Review</code>, and a derived aggregation over <code>Payment</code>) and groups results by hotel (<code>GROUP BY h.hotel_id, ...</code>) with a <code>HAVING COUNT(DISTINCT rm.room_id) &gt; 0</code> filter.</p>
<p>A subtle relational challenge arises when joining <code>Reservation_Room</code> (N-M) with <code>Payment</code> (1-N): a naive join duplicates payment amounts for multi-room reservations. Our procedure avoids this fan-out trap by pre-aggregating payments per hotel in a derived subquery anchored on each reservation's canonical <code>MIN(room_id)</code>, while using <code>COUNT(DISTINCT ...)</code> for rooms, occupied rooms, active reservations, and reviews. Figure 14 shows the live Admin report rendered for 4+ star hotels, and Figure 15 displays the exact MariaDB result set returned by <code>CALL sp_report_hotel_performance(4, 10, 0)</code>.</p>

<div class="figure">
    <img src="file:///{IMG}/14_complex_join_ui.png" alt="Complex JOIN UI">
    <div class="figure-caption">Figure 14: Live Admin Analytics page (<code>admin_reports.php</code>) displaying the 6-table JOIN + GROUP BY report.</div>
</div>
<div class="figure">
    <img src="file:///{IMG}/15_complex_join_db.png" alt="Complex JOIN DB">
    <div class="figure-caption">Figure 15: Live MariaDB output of <code>CALL sp_report_hotel_performance(4, 10, 0)</code>.</div>
</div>

<div class="contrib-box"><strong>Section 4 Participation:</strong> Emre Ayan 20%, D&uuml;ha Tutal 20%, Kerem Bilginer 20%, Emirhan &Ccedil;oban 20%, Kardelen Bayraktar 20%.</div>

<h2>5. Data Traffic Efficiency Study</h2>
<p>To quantitatively evaluate data-traffic reduction between the database server and the PHP web tier, we benchmarked three representative operations directly against the live <code>hotel_chain_db</code> instance: (1) Reservation listing, (2) Hotel performance analytics, and (3) Hotel directory browsing. For each operation, we compared a <em>Naive</em> approach (<code>SELECT *</code> without server-side filtering, aggregation, or pagination) against our <em>Optimized</em> stored procedures, which apply strict column projection, server-side <code>WHERE</code>/<code>GROUP BY</code> processing, and <code>LIMIT/OFFSET</code> pagination. Table 4 presents the measured row counts and raw payload sizes in bytes.</p>

<div class="table-caption">Table 4: Quantitative comparison of database-to-application data traffic (Naive vs. Optimized Stored Procedures).</div>
<table>
    <thead>
        <tr>
            <th>Operation</th>
            <th>Naive Rows</th>
            <th>Naive Payload</th>
            <th>Optimized Rows</th>
            <th>Optimized Payload</th>
            <th>Traffic Reduction</th>
        </tr>
    </thead>
    <tbody>
        <tr>
            <td>Reservation Listing (<code>sp_get_all_reservations</code>)</td>
            <td>1,561</td>
            <td>462,223 B (451.4 KB)</td>
            <td>2</td>
            <td>273 B (0.27 KB)</td>
            <td><strong>99.94%</strong></td>
        </tr>
        <tr>
            <td>Hotel Analytics (<code>sp_report_hotel_performance</code>)</td>
            <td>2,516</td>
            <td>467,870 B (456.9 KB)</td>
            <td>15</td>
            <td>1,076 B (1.05 KB)</td>
            <td><strong>99.77%</strong></td>
        </tr>
        <tr>
            <td>Hotel Directory (<code>sp_list_hotels</code>)</td>
            <td>100</td>
            <td>6,704 B (6.55 KB)</td>
            <td>4</td>
            <td>211 B (0.21 KB)</td>
            <td><strong>96.85%</strong></td>
        </tr>
    </tbody>
</table>

<p>The measurements in Table 4 demonstrate that pushing filtering, aggregation, and pagination into MariaDB stored procedures eliminates over 96%&ndash;99.9% of unnecessary network payload compared to fetching raw tables into PHP memory, while also preventing sensitive columns such as <code>password_hash</code> from ever traversing the network unnecessarily.</p>

<div class="contrib-box"><strong>Section 5 Participation:</strong> Emre Ayan 20%, D&uuml;ha Tutal 20%, Kerem Bilginer 20%, Emirhan &Ccedil;oban 20%, Kardelen Bayraktar 20%.</div>

<h2>6. Team Member Contributions</h2>
<p>In accordance with the course evaluation guidelines, Table 5 explicitly documents the individual contributions and equal participation percentage of every Group02 member across all Part 2 deliverables.</p>

<div class="table-caption">Table 5: Individual member contributions to Project Part 2.</div>
<table>
    <thead><tr><th>Student Name</th><th>Student No</th><th>Specific Contributions</th><th>Contribution (%)</th></tr></thead>
    <tbody>
        <tr><td>Emre Ayan</td><td>230610049</td><td>Auth/search/booking stored procedures, Dockerfile &amp; Docker Compose configuration, Section 1 &amp; 2 drafting</td><td>20%</td></tr>
        <tr><td>D&uuml;ha Tutal</td><td>230610012</td><td>All 5 database triggers, transactional check-in/check-out procedures, MariaDB verification</td><td>20%</td></tr>
        <tr><td>Kerem Bilginer</td><td>230610014</td><td>PHP/PDO <code>call_sp()</code> wrapper, session &amp; RBAC middleware, multi-page HTML/CSS frontend</td><td>20%</td></tr>
        <tr><td>Emirhan &Ccedil;oban</td><td>230610001</td><td>Complex 6-table JOIN + GROUP BY procedure, Admin Reports page, quantitative efficiency benchmarks</td><td>20%</td></tr>
        <tr><td>Kardelen Bayraktar</td><td>230610053</td><td>End-to-end functional testing of all 5 DB-modifying workflows, screenshot capture, final PDF formatting</td><td>20%</td></tr>
    </tbody>
</table>

<h2>7. Use of Generative AI &amp; References</h2>
<p>In compliance with the CSE 301 ethical guidelines [1], [2], generative AI assistants were used to assist in scaffolding PHP templates, refining SQL stored procedure syntax, and formatting the HTML-to-PDF report structure. All SQL logic, triggers, PHP code, and quantitative efficiency metrics were executed, verified, and audited by Group02 on a live MariaDB 10.11 / PHP 8.2 Docker environment. The team takes full technical and ethical responsibility for all submitted work.</p>

<h3>References</h3>
<ul>
    <li>[1] CSE 301 Database Management, Fall 2026. <em>Project Specification &amp; Guidelines</em>. Course document.</li>
    <li>[2] CSE 301 Database Management, Fall 2026. <em>Course Introduction &amp; Mechanics</em>. Course document.</li>
    <li>[3] R. Ramakrishnan and J. Gehrke, <em>Database Management Systems</em>, 3rd ed. New York, NY, USA: McGraw-Hill, 2003.</li>
    <li>[4] MariaDB Foundation, <em>MariaDB 10.11 Documentation: Stored Procedures, Triggers, and Transactions</em>. https://mariadb.com/kb/en/ (accessed December 2026).</li>
    <li>[5] The PHP Group, <em>PHP 8.2 Manual: PDO Prepared Statements and Session Management</em>. https://www.php.net/manual/en/ (accessed December 2026).</li>
</ul>

</body>
</html>
"""

with open(HTML_PATH, "w", encoding="utf-8") as f:
    f.write(html_doc)

subprocess.run([
    CHROME, "--headless=new", "--disable-gpu",
    "--print-to-pdf-no-header",
    f"--print-to-pdf={PDF_PATH}",
    f"file:///{HTML_PATH.replace(os.sep, '/')}"
], check=True)

print(f"PDF generated successfully: {PDF_PATH} ({os.path.getsize(PDF_PATH)} bytes)")
