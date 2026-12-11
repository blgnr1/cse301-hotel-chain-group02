"""
CSE 301 Database Management - Fall 2026 - Group02
Automated End-to-End Verification, Real Screenshot Capture & Efficiency Study Script
"""
import os
import re
import json
import subprocess
import tempfile
import html
import requests

BASE_URL = "http://localhost:8085"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
OUT_DIR = r"c:\Users\kerem\Desktop\bos\Group02_Part2\screenshots"
REPORT_DIR = r"c:\Users\kerem\Desktop\bos\Group02_Part2\report"
os.makedirs(OUT_DIR, exist_ok=True)

def run_sql(sql: str) -> str:
    cmd = ["docker", "exec", "group02_hotel_db", "mariadb", "-u", "root", "-prootpassword", "hotel_chain_db", "-t", "-e", sql]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        raise RuntimeError(f"SQL failed: {res.stderr}")
    return res.stdout.strip()

def screenshot_html(html_content: str, out_png: str, width: int = 1280, height: int = 860):
    # Inject <base href="http://localhost:8085/"> so /style.css loads identically to live browser
    if "<head>" in html_content:
        html_content = html_content.replace("<head>", f'<head><base href="{BASE_URL}/">', 1)
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as f:
        f.write(html_content)
        tmp_path = f.name
    try:
        subprocess.run([
            CHROME, "--headless=new", "--disable-gpu",
            f"--window-size={width},{height}",
            f"--screenshot={out_png}",
            f"file:///{tmp_path.replace(os.sep, '/')}"
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    finally:
        os.unlink(tmp_path)

def screenshot_terminal(title: str, blocks: list, out_png: str, width: int = 1180, height: int = 560):
    body = []
    for cmd_text, out_text in blocks:
        body.append(f'<div class="cmd">$ {html.escape(cmd_text)}</div>')
        body.append(f'<pre class="out">{html.escape(out_text)}</pre>')
    doc = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
    body {{ margin:0; padding:18px 22px; background:#0f172a; color:#e2e8f0; font-family:Consolas,"Courier New",monospace; font-size:13px; }}
    .hdr {{ color:#38bdf8; font-weight:700; margin-bottom:10px; border-bottom:1px solid #334155; padding-bottom:6px; }}
    .cmd {{ color:#4ade80; font-weight:700; margin-top:10px; }}
    .out {{ margin:4px 0 10px 0; white-space:pre; color:#f1f5f9; line-height:1.35; }}
    </style></head><body><div class="hdr">{html.escape(title)}</div>{''.join(body)}</body></html>"""
    screenshot_html(doc, out_png, width=width, height=height)

metrics = {}

# 0. DB Verification screenshot (Tables, Stored Procedures, Triggers)
db_verify_1 = run_sql(
    "SELECT 'Tables' AS Object_Type, COUNT(*) AS Count FROM information_schema.tables WHERE table_schema='hotel_chain_db' "
    "UNION ALL SELECT 'Stored Procedures', COUNT(*) FROM information_schema.routines WHERE routine_schema='hotel_chain_db' AND routine_type='PROCEDURE' "
    "UNION ALL SELECT 'Triggers', COUNT(*) FROM information_schema.triggers WHERE trigger_schema='hotel_chain_db';"
)
db_verify_2 = run_sql(
    "SELECT TRIGGER_NAME, EVENT_MANIPULATION, EVENT_OBJECT_TABLE, ACTION_TIMING "
    "FROM information_schema.triggers WHERE trigger_schema='hotel_chain_db' ORDER BY TRIGGER_NAME;"
)
screenshot_terminal(
    "MariaDB 10.11 Verification — hotel_chain_db Objects & Triggers",
    [
        ("mariadb -u root -p hotel_chain_db -e \"SELECT ... information_schema (Tables, Procedures, Triggers)\"", db_verify_1),
        ("mariadb -u root -p hotel_chain_db -e \"SELECT TRIGGER_NAME, EVENT_MANIPULATION, EVENT_OBJECT_TABLE, ACTION_TIMING ...\"", db_verify_2),
    ],
    os.path.join(OUT_DIR, "01_db_verification.png"),
    height=460
)

# 1. Login Page screenshot
s_guest = requests.Session()
r_login = s_guest.get(f"{BASE_URL}/login.php")
screenshot_html(r_login.text, os.path.join(OUT_DIR, "02_ui_login.png"), height=620)

# Log in as Guest (mehmetkorkmaz1)
r_post = s_guest.post(f"{BASE_URL}/login.php", data={
    "account_type": "guest", "username": "mehmetkorkmaz1", "password": "Demo@2026"
})
assert "Welcome," in r_post.text, "Guest login failed!"
screenshot_html(r_post.text, os.path.join(OUT_DIR, "03_ui_guest_dashboard.png"), height=780)

# ============================================================
# FUNCTION 1: Search Available Rooms & Create Reservation (+ Trigger total_amount)
# ============================================================
before_f1 = run_sql("SELECT COUNT(*) AS reservation_count, MAX(reservation_id) AS max_res_id FROM Reservation;")
r_rooms = s_guest.get(f"{BASE_URL}/rooms.php", params={
    "hotel_id": 1, "check_in": "2026-12-20", "check_out": "2026-12-23", "capacity": 2
})
# Find first available room_id from the form
m_room = re.search(r'name="book_room_id" value="(\d+)"', r_rooms.text)
assert m_room, "No available room found!"
room_id = int(m_room.group(1))

r_book = s_guest.post(f"{BASE_URL}/rooms.php", data={
    "book_room_id": room_id, "hotel_id": 1, "check_in": "2026-12-20", "check_out": "2026-12-23", "capacity": 2
})
m_res = re.search(r"Reservation #(\d+) created", r_book.text)
assert m_res, f"Booking failed: {r_book.text[:500]}"
res_id = int(m_res.group(1))
metrics["demo_res_id"] = res_id
metrics["demo_room_id"] = room_id

screenshot_html(r_book.text, os.path.join(OUT_DIR, "04_f1_ui_create_reservation.png"), height=820)
after_f1 = run_sql(
    f"SELECT r.reservation_id, r.check_in, r.check_out, r.status, r.total_amount, rr.room_id, rt.base_price "
    f"FROM Reservation r JOIN Reservation_Room rr ON r.reservation_id=rr.reservation_id "
    f"JOIN Room rm ON rr.room_id=rm.room_id JOIN RoomType rt ON rm.type_id=rt.type_id "
    f"WHERE r.reservation_id={res_id};"
)
screenshot_terminal(
    f"Function 1 DB Proof — Create Reservation #{res_id} & trg_after_insert_reservation_room",
    [
        ("BEFORE: SELECT COUNT(*) AS reservation_count, MAX(reservation_id) FROM Reservation;", before_f1),
        (f"AFTER: SELECT r.reservation_id, check_in, check_out, status, total_amount, rr.room_id, base_price ... WHERE reservation_id={res_id};", after_f1),
    ],
    os.path.join(OUT_DIR, "05_f1_db_create_reservation.png"),
    height=380
)

# ============================================================
# FUNCTION 2: Order Extra Service (+ Trigger total_amount update)
# ============================================================
before_f2 = run_sql(f"SELECT reservation_id, status, total_amount FROM Reservation WHERE reservation_id={res_id};")
r_det = s_guest.get(f"{BASE_URL}/reservation_detail.php?id={res_id}")
m_svc = re.search(r'<option value="(\d+)">', r_det.text)
svc_id = int(m_svc.group(1))

r_order = s_guest.post(f"{BASE_URL}/reservation_detail.php?id={res_id}", data={
    "reservation_id": res_id, "action": "order_service",
    "service_id": svc_id, "quantity": 2, "order_date": "2026-12-21"
})
assert "Trigger automatically updated" in r_order.text, "Service order failed!"
screenshot_html(r_order.text, os.path.join(OUT_DIR, "06_f2_ui_order_service.png"), height=860)

after_f2_res = run_sql(f"SELECT reservation_id, status, total_amount FROM Reservation WHERE reservation_id={res_id};")
after_f2_rs = run_sql(
    f"SELECT rs.reservation_id, s.service_name, s.price, rs.quantity, (s.price*rs.quantity) AS line_total, rs.order_date "
    f"FROM Reservation_Service rs JOIN Service s ON rs.service_id=s.service_id WHERE rs.reservation_id={res_id};"
)
screenshot_terminal(
    f"Function 2 DB Proof — Order Extra Service & trg_after_insert_reservation_service",
    [
        (f"BEFORE: SELECT reservation_id, status, total_amount FROM Reservation WHERE reservation_id={res_id};", before_f2),
        (f"AFTER (Reservation_Service): SELECT ... WHERE reservation_id={res_id};", after_f2_rs),
        (f"AFTER (Reservation): SELECT reservation_id, status, total_amount FROM Reservation WHERE reservation_id={res_id};", after_f2_res),
    ],
    os.path.join(OUT_DIR, "07_f2_db_order_service.png"),
    height=460
)

# ============================================================
# FUNCTION 3: Receptionist Check-In & Check-Out (Reservation.status & Room.status)
# ============================================================
s_rec = requests.Session()
r_rec_login = s_rec.post(f"{BASE_URL}/login.php", data={
    "account_type": "staff", "username": "emma.brown1", "password": "Demo@2026"
})
assert "RECEPTIONIST" in r_rec_login.text, "Receptionist login failed!"

before_f3 = run_sql(
    f"SELECT r.reservation_id, r.status AS res_status, r.staff_id, rm.room_id, rm.room_number, rm.status AS room_status "
    f"FROM Reservation r JOIN Reservation_Room rr ON r.reservation_id=rr.reservation_id "
    f"JOIN Room rm ON rr.room_id=rm.room_id WHERE r.reservation_id={res_id};"
)
r_ci = s_rec.post(f"{BASE_URL}/reservation_detail.php?id={res_id}", data={
    "reservation_id": res_id, "action": "checkin"
})
assert "Check-in completed" in r_ci.text, "Check-in failed!"
screenshot_html(r_ci.text, os.path.join(OUT_DIR, "08_f3_ui_checkin.png"), height=860)

mid_f3 = run_sql(
    f"SELECT r.reservation_id, r.status AS res_status, r.staff_id, rm.room_id, rm.room_number, rm.status AS room_status "
    f"FROM Reservation r JOIN Reservation_Room rr ON r.reservation_id=rr.reservation_id "
    f"JOIN Room rm ON rr.room_id=rm.room_id WHERE r.reservation_id={res_id};"
)
# Perform Check-Out as well
r_co = s_rec.post(f"{BASE_URL}/reservation_detail.php?id={res_id}", data={
    "reservation_id": res_id, "action": "checkout"
})
assert "Check-out completed" in r_co.text, "Check-out failed!"
after_f3 = run_sql(
    f"SELECT r.reservation_id, r.status AS res_status, r.staff_id, rm.room_id, rm.room_number, rm.status AS room_status "
    f"FROM Reservation r JOIN Reservation_Room rr ON r.reservation_id=rr.reservation_id "
    f"JOIN Room rm ON rr.room_id=rm.room_id WHERE r.reservation_id={res_id};"
)
screenshot_terminal(
    f"Function 3 DB Proof — Check-In & Check-Out State Transitions (Reservation & Room)",
    [
        ("BEFORE CHECK-IN:", before_f3),
        ("AFTER CHECK-IN (sp_checkin_reservation):", mid_f3),
        ("AFTER CHECK-OUT (sp_checkout_reservation):", after_f3),
    ],
    os.path.join(OUT_DIR, "09_f3_db_checkin_checkout.png"),
    height=480
)

# ============================================================
# FUNCTION 4: Record Payment (+ Trigger overpayment prevention)
# ============================================================
before_f4 = run_sql(
    f"SELECT r.reservation_id, r.total_amount, COALESCE(SUM(p.amount),0) AS paid "
    f"FROM Reservation r LEFT JOIN Payment p ON r.reservation_id=p.reservation_id "
    f"WHERE r.reservation_id={res_id} GROUP BY r.reservation_id, r.total_amount;"
)
# Extract total_amount
tot_str = run_sql(f"SELECT total_amount FROM Reservation WHERE reservation_id={res_id};").splitlines()[-2].strip("| ").strip()
r_pay = s_rec.post(f"{BASE_URL}/reservation_detail.php?id={res_id}", data={
    "reservation_id": res_id, "action": "record_payment",
    "amount": tot_str, "method": "credit_card", "payment_date": "2026-12-23"
})
assert "recorded (credit_card)" in r_pay.text, "Payment failed!"
screenshot_html(r_pay.text, os.path.join(OUT_DIR, "10_f4_ui_payment.png"), height=860)

after_f4 = run_sql(
    f"SELECT p.payment_id, p.reservation_id, p.amount, p.method, p.payment_date, r.total_amount, "
    f"(r.total_amount - (SELECT SUM(amount) FROM Payment WHERE reservation_id=r.reservation_id)) AS remaining "
    f"FROM Payment p JOIN Reservation r ON p.reservation_id=r.reservation_id WHERE p.reservation_id={res_id};"
)
screenshot_terminal(
    f"Function 4 DB Proof — Record Payment & Balance Settlement (sp_record_payment)",
    [
        ("BEFORE PAYMENT:", before_f4),
        ("AFTER PAYMENT:", after_f4),
    ],
    os.path.join(OUT_DIR, "11_f4_db_payment.png"),
    height=380
)

# ============================================================
# FUNCTION 5: Submit Stay Review (Completed-only Trigger + 1-1 UNIQUE)
# ============================================================
before_f5 = run_sql(f"SELECT COUNT(*) AS review_count FROM Review WHERE reservation_id={res_id};")
r_rev = s_guest.post(f"{BASE_URL}/reservation_detail.php?id={res_id}", data={
    "reservation_id": res_id, "action": "submit_review",
    "rating": 5, "comment": "Excellent stay, smooth check-in and great service!", "review_date": "2026-12-24"
})
assert "Review submitted successfully" in r_rev.text, "Review failed!"
screenshot_html(r_rev.text, os.path.join(OUT_DIR, "12_f5_ui_review.png"), height=860)

after_f5 = run_sql(f"SELECT review_id, reservation_id, rating, `comment`, review_date FROM Review WHERE reservation_id={res_id};")
screenshot_terminal(
    f"Function 5 DB Proof — Submit Review (trg_before_insert_review & 1-1 UNIQUE)",
    [
        ("BEFORE REVIEW:", before_f5),
        ("AFTER REVIEW (sp_submit_review):", after_f5),
    ],
    os.path.join(OUT_DIR, "13_f5_db_review.png"),
    height=380
)

# ============================================================
# COMPLEX JOIN + GROUP BY QUERY: Admin Hotel Performance Report
# ============================================================
s_adm = requests.Session()
r_adm_login = s_adm.post(f"{BASE_URL}/login.php", data={
    "account_type": "staff", "username": "anna.simsek4", "password": "Demo@2026"
})
assert "ADMIN" in r_adm_login.text, "Admin login failed!"
r_rep = s_adm.get(f"{BASE_URL}/admin_reports.php?min_star=4")
screenshot_html(r_rep.text, os.path.join(OUT_DIR, "14_complex_join_ui.png"), height=900)

complex_sql_out = run_sql("CALL sp_report_hotel_performance(4, 10, 0);")
screenshot_terminal(
    "Complex 6-Table JOIN + GROUP BY + HAVING Output (CALL sp_report_hotel_performance(4, 10, 0))",
    [
        ("mariadb -u root -p hotel_chain_db -e \"CALL sp_report_hotel_performance(4, 10, 0);\"", complex_sql_out),
    ],
    os.path.join(OUT_DIR, "15_complex_join_db.png"),
    height=460
)

# ============================================================
# EFFICIENCY STUDY: Measure actual rows & payload bytes (Naive vs Optimized)
# ============================================================
def measure_query(sql: str):
    cmd = ["docker", "exec", "group02_hotel_db", "mariadb", "-u", "root", "-prootpassword", "hotel_chain_db", "-N", "-B", "-e", sql]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    lines = [l for l in res.stdout.splitlines() if l.strip()]
    return len(lines), len(res.stdout.encode("utf-8"))

naive_1 = measure_query("SELECT * FROM Reservation r JOIN Guest g ON r.guest_id=g.guest_id JOIN Reservation_Room rr ON r.reservation_id=rr.reservation_id JOIN Room rm ON rr.room_id=rm.room_id JOIN Hotel h ON rm.hotel_id=h.hotel_id;")
opt_1   = measure_query("CALL sp_get_all_reservations('confirmed', 1, 20, 0);")

naive_2 = measure_query("SELECT * FROM Hotel h JOIN Room rm ON h.hotel_id=rm.hotel_id LEFT JOIN Reservation_Room rr ON rm.room_id=rr.room_id LEFT JOIN Reservation r ON rr.reservation_id=r.reservation_id LEFT JOIN Payment p ON r.reservation_id=p.reservation_id;")
opt_2   = measure_query("CALL sp_report_hotel_performance(4, 15, 0);")

naive_3 = measure_query("SELECT * FROM Hotel;")
opt_3   = measure_query("CALL sp_list_hotels('Istanbul', 10, 0);")

metrics["efficiency"] = {
    "reservations_naive": naive_1, "reservations_opt": opt_1,
    "analytics_naive": naive_2,    "analytics_opt": opt_2,
    "hotels_naive": naive_3,       "hotels_opt": opt_3,
}

with open(os.path.join(REPORT_DIR, "metrics.json"), "w", encoding="utf-8") as f:
    json.dump(metrics, f, indent=2)

print("ALL TESTS PASSED AND 15 SCREENSHOTS CAPTURED!")
print(json.dumps(metrics, indent=2))
