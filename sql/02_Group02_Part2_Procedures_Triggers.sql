-- ============================================================
-- CSE 301 Database Management - Fall 2026
-- Project Part 2: Stored Procedures and Triggers
-- Group ID : Group02
-- Project  : Hotel Chain Reservation System
-- Members  : Emre Ayan          - 230610049
--            Duha Tutal         - 230610012
--            Kerem Bilginer     - 230610014
--            Emirhan Coban      - 230610001
--            Kardelen Bayraktar - 230610053
-- ============================================================

USE hotel_chain_db;

-- Drop existing triggers and procedures for idempotent re-execution
DROP TRIGGER IF EXISTS trg_before_insert_reservation_room;
DROP TRIGGER IF EXISTS trg_after_insert_reservation_room;
DROP TRIGGER IF EXISTS trg_after_insert_reservation_service;
DROP TRIGGER IF EXISTS trg_before_insert_payment;
DROP TRIGGER IF EXISTS trg_before_insert_review;

DROP PROCEDURE IF EXISTS sp_login_staff;
DROP PROCEDURE IF EXISTS sp_login_guest;
DROP PROCEDURE IF EXISTS sp_register_guest;
DROP PROCEDURE IF EXISTS sp_list_hotels;
DROP PROCEDURE IF EXISTS sp_search_available_rooms;
DROP PROCEDURE IF EXISTS sp_create_reservation;
DROP PROCEDURE IF EXISTS sp_get_guest_reservations;
DROP PROCEDURE IF EXISTS sp_get_all_reservations;
DROP PROCEDURE IF EXISTS sp_get_reservation_detail;
DROP PROCEDURE IF EXISTS sp_get_hotel_services;
DROP PROCEDURE IF EXISTS sp_order_service;
DROP PROCEDURE IF EXISTS sp_get_reservation_services;
DROP PROCEDURE IF EXISTS sp_checkin_reservation;
DROP PROCEDURE IF EXISTS sp_checkout_reservation;
DROP PROCEDURE IF EXISTS sp_cancel_reservation;
DROP PROCEDURE IF EXISTS sp_record_payment;
DROP PROCEDURE IF EXISTS sp_get_reservation_payments;
DROP PROCEDURE IF EXISTS sp_submit_review;
DROP PROCEDURE IF EXISTS sp_get_hotel_reviews;
DROP PROCEDURE IF EXISTS sp_report_hotel_performance;
DROP PROCEDURE IF EXISTS sp_admin_add_hotel;
DROP PROCEDURE IF EXISTS sp_admin_add_service;

DELIMITER $$

-- ============================================================
-- SECTION 1: TRIGGERS (5 Triggers)
-- ============================================================

-- Trigger 1: Prevent overlapping room bookings for non-cancelled reservations
CREATE TRIGGER trg_before_insert_reservation_room
BEFORE INSERT ON Reservation_Room
FOR EACH ROW
BEGIN
    DECLARE v_check_in DATE;
    DECLARE v_check_out DATE;
    DECLARE v_overlap_count INT DEFAULT 0;

    SELECT check_in, check_out
    INTO v_check_in, v_check_out
    FROM Reservation
    WHERE reservation_id = NEW.reservation_id;

    SELECT COUNT(*)
    INTO v_overlap_count
    FROM Reservation_Room rr
    INNER JOIN Reservation r ON rr.reservation_id = r.reservation_id
    WHERE rr.room_id = NEW.room_id
      AND r.reservation_id <> NEW.reservation_id
      AND r.status <> 'cancelled'
      AND r.check_in < v_check_out
      AND r.check_out > v_check_in;

    IF v_overlap_count > 0 THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Room is already booked for an overlapping date range.';
    END IF;
END$$

-- Trigger 2: Automatically update Reservation.total_amount when a room is added
CREATE TRIGGER trg_after_insert_reservation_room
AFTER INSERT ON Reservation_Room
FOR EACH ROW
BEGIN
    DECLARE v_nights INT;
    DECLARE v_base_price DECIMAL(8,2);

    SELECT DATEDIFF(check_out, check_in)
    INTO v_nights
    FROM Reservation
    WHERE reservation_id = NEW.reservation_id;

    SELECT rt.base_price
    INTO v_base_price
    FROM Room rm
    INNER JOIN RoomType rt ON rm.type_id = rt.type_id
    WHERE rm.room_id = NEW.room_id;

    UPDATE Reservation
    SET total_amount = total_amount + (v_nights * v_base_price)
    WHERE reservation_id = NEW.reservation_id;
END$$

-- Trigger 3: Automatically update Reservation.total_amount when a service is ordered
CREATE TRIGGER trg_after_insert_reservation_service
AFTER INSERT ON Reservation_Service
FOR EACH ROW
BEGIN
    DECLARE v_price DECIMAL(8,2);

    SELECT price
    INTO v_price
    FROM Service
    WHERE service_id = NEW.service_id;

    UPDATE Reservation
    SET total_amount = total_amount + (v_price * NEW.quantity)
    WHERE reservation_id = NEW.reservation_id;
END$$

-- Trigger 4: Prevent overpayment or payment on cancelled reservations
CREATE TRIGGER trg_before_insert_payment
BEFORE INSERT ON Payment
FOR EACH ROW
BEGIN
    DECLARE v_total DECIMAL(10,2);
    DECLARE v_paid DECIMAL(10,2);
    DECLARE v_status VARCHAR(20);

    SELECT total_amount, status
    INTO v_total, v_status
    FROM Reservation
    WHERE reservation_id = NEW.reservation_id;

    IF v_status = 'cancelled' THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Cannot record payment for a cancelled reservation.';
    END IF;

    SELECT COALESCE(SUM(amount), 0)
    INTO v_paid
    FROM Payment
    WHERE reservation_id = NEW.reservation_id;

    IF (v_paid + NEW.amount) > v_total THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Payment exceeds the remaining balance of the reservation.';
    END IF;
END$$

-- Trigger 5: Allow reviews only for completed reservations
CREATE TRIGGER trg_before_insert_review
BEFORE INSERT ON Review
FOR EACH ROW
BEGIN
    DECLARE v_status VARCHAR(20);

    SELECT status
    INTO v_status
    FROM Reservation
    WHERE reservation_id = NEW.reservation_id;

    IF v_status <> 'completed' THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Reviews can only be submitted for completed stays.';
    END IF;
END$$

-- ============================================================
-- SECTION 2: STORED PROCEDURES (22 Procedures)
-- ============================================================

-- SP 1 [3-table JOIN]: Authenticate staff and return hotel/department context
CREATE PROCEDURE sp_login_staff(IN p_username VARCHAR(50))
BEGIN
    SELECT s.staff_id, s.first_name, s.last_name, s.`position`, s.role,
           s.username, s.password_hash, d.dept_id, d.dept_name,
           h.hotel_id, h.name AS hotel_name
    FROM Staff s
    INNER JOIN Department d ON s.dept_id = d.dept_id
    INNER JOIN Hotel h ON d.hotel_id = h.hotel_id
    WHERE s.username = p_username
    LIMIT 1;
END$$

-- SP 2: Authenticate guest
CREATE PROCEDURE sp_login_guest(IN p_username VARCHAR(50))
BEGIN
    SELECT guest_id, first_name, last_name, email, phone, nationality,
           username, password_hash
    FROM Guest
    WHERE username = p_username
    LIMIT 1;
END$$

-- SP 3: Register a new guest
CREATE PROCEDURE sp_register_guest(
    IN p_first_name VARCHAR(50),
    IN p_last_name VARCHAR(50),
    IN p_email VARCHAR(100),
    IN p_phone VARCHAR(20),
    IN p_nationality VARCHAR(40),
    IN p_username VARCHAR(50),
    IN p_password_hash VARCHAR(255)
)
BEGIN
    INSERT INTO Guest (first_name, last_name, email, phone, nationality, username, password_hash)
    VALUES (p_first_name, p_last_name, p_email, p_phone, p_nationality, p_username, p_password_hash);
    SELECT LAST_INSERT_ID() AS guest_id;
END$$

-- SP 4: List hotels with optional city filter and pagination (traffic-efficient)
CREATE PROCEDURE sp_list_hotels(
    IN p_city VARCHAR(60),
    IN p_limit INT,
    IN p_offset INT
)
BEGIN
    SELECT hotel_id, name, city, star_rating, phone
    FROM Hotel
    WHERE (p_city IS NULL OR p_city = '' OR city LIKE CONCAT('%', p_city, '%'))
    ORDER BY star_rating DESC, name ASC
    LIMIT p_limit OFFSET p_offset;
END$$

-- SP 5 [5-table JOIN]: Search available rooms for a hotel, date range, and capacity
CREATE PROCEDURE sp_search_available_rooms(
    IN p_hotel_id INT,
    IN p_check_in DATE,
    IN p_check_out DATE,
    IN p_min_capacity TINYINT,
    IN p_limit INT,
    IN p_offset INT
)
BEGIN
    SELECT rm.room_id, rm.room_number, rm.`floor`, rm.status,
           h.hotel_id, h.name AS hotel_name, h.city,
           rt.type_name, rt.capacity, rt.base_price,
           DATEDIFF(p_check_out, p_check_in) * rt.base_price AS estimated_total,
           COALESCE(GROUP_CONCAT(DISTINCT a.amenity_name ORDER BY a.amenity_name SEPARATOR ', '), 'Standard') AS amenities
    FROM Room rm
    INNER JOIN Hotel h ON rm.hotel_id = h.hotel_id
    INNER JOIN RoomType rt ON rm.type_id = rt.type_id
    LEFT JOIN RoomType_Amenity rta ON rt.type_id = rta.type_id
    LEFT JOIN Amenity a ON rta.amenity_id = a.amenity_id
    WHERE (p_hotel_id IS NULL OR p_hotel_id = 0 OR rm.hotel_id = p_hotel_id)
      AND rm.status <> 'maintenance'
      AND rt.capacity >= p_min_capacity
      AND rm.room_id NOT IN (
          SELECT rr.room_id
          FROM Reservation_Room rr
          INNER JOIN Reservation r ON rr.reservation_id = r.reservation_id
          WHERE r.status <> 'cancelled'
            AND r.check_in < p_check_out
            AND r.check_out > p_check_in
      )
    GROUP BY rm.room_id, rm.room_number, rm.`floor`, rm.status,
             h.hotel_id, h.name, h.city, rt.type_name, rt.capacity, rt.base_price
    ORDER BY rt.base_price ASC, rm.room_id ASC
    LIMIT p_limit OFFSET p_offset;
END$$

-- SP 6: Create a reservation and assign a room (triggers overlap check + total_amount)
CREATE PROCEDURE sp_create_reservation(
    IN p_guest_id INT,
    IN p_staff_id INT,
    IN p_room_id INT,
    IN p_check_in DATE,
    IN p_check_out DATE
)
BEGIN
    DECLARE v_res_id INT;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;
        INSERT INTO Reservation (check_in, check_out, status, total_amount, guest_id, staff_id)
        VALUES (p_check_in, p_check_out, 'confirmed', 0.00, p_guest_id, p_staff_id);

        SET v_res_id = LAST_INSERT_ID();

        INSERT INTO Reservation_Room (reservation_id, room_id)
        VALUES (v_res_id, p_room_id);
    COMMIT;

    SELECT reservation_id, check_in, check_out, status, total_amount, guest_id, staff_id
    FROM Reservation
    WHERE reservation_id = v_res_id;
END$$

-- SP 7 [6-table JOIN + GROUP BY]: Guest's own reservations with rooms, balance, and review info
CREATE PROCEDURE sp_get_guest_reservations(
    IN p_guest_id INT,
    IN p_limit INT,
    IN p_offset INT
)
BEGIN
    SELECT r.reservation_id, r.check_in, r.check_out, r.status, r.total_amount,
           h.hotel_id, h.name AS hotel_name, h.city,
           GROUP_CONCAT(DISTINCT CONCAT(rm.room_number, ' (', rt.type_name, ')') SEPARATOR ', ') AS rooms,
           COALESCE(p.paid_amount, 0.00) AS paid_amount,
           (r.total_amount - COALESCE(p.paid_amount, 0.00)) AS remaining_balance,
           rv.review_id, rv.rating
    FROM Reservation r
    INNER JOIN Reservation_Room rr ON r.reservation_id = rr.reservation_id
    INNER JOIN Room rm ON rr.room_id = rm.room_id
    INNER JOIN Hotel h ON rm.hotel_id = h.hotel_id
    INNER JOIN RoomType rt ON rm.type_id = rt.type_id
    LEFT JOIN (
        SELECT reservation_id, SUM(amount) AS paid_amount
        FROM Payment
        GROUP BY reservation_id
    ) p ON r.reservation_id = p.reservation_id
    LEFT JOIN Review rv ON r.reservation_id = rv.reservation_id
    WHERE r.guest_id = p_guest_id
    GROUP BY r.reservation_id, r.check_in, r.check_out, r.status, r.total_amount,
             h.hotel_id, h.name, h.city, p.paid_amount, rv.review_id, rv.rating
    ORDER BY r.reservation_id DESC
    LIMIT p_limit OFFSET p_offset;
END$$

-- SP 8 [6-table JOIN + GROUP BY]: All reservations for Receptionist / Admin with filters
CREATE PROCEDURE sp_get_all_reservations(
    IN p_status VARCHAR(20),
    IN p_hotel_id INT,
    IN p_limit INT,
    IN p_offset INT
)
BEGIN
    SELECT r.reservation_id, r.check_in, r.check_out, r.status, r.total_amount,
           CONCAT(g.first_name, ' ', g.last_name) AS guest_name, g.email AS guest_email,
           h.hotel_id, h.name AS hotel_name,
           GROUP_CONCAT(DISTINCT rm.room_number ORDER BY rm.room_number SEPARATOR ', ') AS room_numbers,
           COALESCE(CONCAT(s.first_name, ' ', s.last_name), 'Online') AS handled_by,
           COALESCE(p.paid_amount, 0.00) AS paid_amount,
           (r.total_amount - COALESCE(p.paid_amount, 0.00)) AS remaining_balance
    FROM Reservation r
    INNER JOIN Guest g ON r.guest_id = g.guest_id
    INNER JOIN Reservation_Room rr ON r.reservation_id = rr.reservation_id
    INNER JOIN Room rm ON rr.room_id = rm.room_id
    INNER JOIN Hotel h ON rm.hotel_id = h.hotel_id
    LEFT JOIN Staff s ON r.staff_id = s.staff_id
    LEFT JOIN (
        SELECT reservation_id, SUM(amount) AS paid_amount
        FROM Payment
        GROUP BY reservation_id
    ) p ON r.reservation_id = p.reservation_id
    WHERE (p_status IS NULL OR p_status = '' OR r.status = p_status)
      AND (p_hotel_id IS NULL OR p_hotel_id = 0 OR h.hotel_id = p_hotel_id)
    GROUP BY r.reservation_id, r.check_in, r.check_out, r.status, r.total_amount,
             g.first_name, g.last_name, g.email, h.hotel_id, h.name,
             s.first_name, s.last_name, p.paid_amount
    ORDER BY r.reservation_id DESC
    LIMIT p_limit OFFSET p_offset;
END$$

-- SP 9 [5-table JOIN]: Detailed view of a single reservation
CREATE PROCEDURE sp_get_reservation_detail(IN p_reservation_id INT)
BEGIN
    SELECT r.reservation_id, r.check_in, r.check_out, r.status, r.total_amount,
           r.guest_id, CONCAT(g.first_name, ' ', g.last_name) AS guest_name, g.email,
           h.hotel_id, h.name AS hotel_name, h.city,
           GROUP_CONCAT(DISTINCT CONCAT(rm.room_number, ' - ', rt.type_name) SEPARATOR ', ') AS rooms,
           COALESCE((SELECT SUM(amount) FROM Payment WHERE reservation_id = r.reservation_id), 0.00) AS paid_amount,
           (r.total_amount - COALESCE((SELECT SUM(amount) FROM Payment WHERE reservation_id = r.reservation_id), 0.00)) AS remaining_balance
    FROM Reservation r
    INNER JOIN Guest g ON r.guest_id = g.guest_id
    INNER JOIN Reservation_Room rr ON r.reservation_id = rr.reservation_id
    INNER JOIN Room rm ON rr.room_id = rm.room_id
    INNER JOIN Hotel h ON rm.hotel_id = h.hotel_id
    INNER JOIN RoomType rt ON rm.type_id = rt.type_id
    WHERE r.reservation_id = p_reservation_id
    GROUP BY r.reservation_id, r.check_in, r.check_out, r.status, r.total_amount,
             r.guest_id, g.first_name, g.last_name, g.email, h.hotel_id, h.name, h.city;
END$$

-- SP 10: List services offered by a hotel
CREATE PROCEDURE sp_get_hotel_services(IN p_hotel_id INT)
BEGIN
    SELECT service_id, service_name, price, hotel_id
    FROM Service
    WHERE hotel_id = p_hotel_id
    ORDER BY service_name ASC;
END$$

-- SP 11: Order an extra service for a reservation (triggers total_amount update)
CREATE PROCEDURE sp_order_service(
    IN p_reservation_id INT,
    IN p_service_id INT,
    IN p_quantity INT,
    IN p_order_date DATE
)
BEGIN
    INSERT INTO Reservation_Service (reservation_id, service_id, quantity, order_date)
    VALUES (p_reservation_id, p_service_id, p_quantity, p_order_date);

    SELECT reservation_id, total_amount
    FROM Reservation
    WHERE reservation_id = p_reservation_id;
END$$

-- SP 12 [3-table JOIN]: Get services ordered for a reservation
CREATE PROCEDURE sp_get_reservation_services(IN p_reservation_id INT)
BEGIN
    SELECT rs.reservation_id, rs.service_id, s.service_name, s.price,
           rs.quantity, (s.price * rs.quantity) AS line_total, rs.order_date,
           h.name AS hotel_name
    FROM Reservation_Service rs
    INNER JOIN Service s ON rs.service_id = s.service_id
    INNER JOIN Hotel h ON s.hotel_id = h.hotel_id
    WHERE rs.reservation_id = p_reservation_id
    ORDER BY rs.order_date DESC;
END$$

-- SP 13: Perform check-in (updates Reservation.status and Room.status)
CREATE PROCEDURE sp_checkin_reservation(
    IN p_reservation_id INT,
    IN p_staff_id INT
)
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;
        UPDATE Reservation
        SET status = 'checked_in', staff_id = p_staff_id
        WHERE reservation_id = p_reservation_id AND status = 'confirmed';

        UPDATE Room rm
        INNER JOIN Reservation_Room rr ON rm.room_id = rr.room_id
        SET rm.status = 'occupied'
        WHERE rr.reservation_id = p_reservation_id;
    COMMIT;

    SELECT r.reservation_id, r.status AS reservation_status, r.staff_id,
           GROUP_CONCAT(CONCAT(rm.room_number, ':', rm.status) SEPARATOR ', ') AS room_statuses
    FROM Reservation r
    INNER JOIN Reservation_Room rr ON r.reservation_id = rr.reservation_id
    INNER JOIN Room rm ON rr.room_id = rm.room_id
    WHERE r.reservation_id = p_reservation_id
    GROUP BY r.reservation_id, r.status, r.staff_id;
END$$

-- SP 14: Perform check-out (updates Reservation.status and Room.status)
CREATE PROCEDURE sp_checkout_reservation(
    IN p_reservation_id INT,
    IN p_staff_id INT
)
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;
        UPDATE Reservation
        SET status = 'completed', staff_id = p_staff_id
        WHERE reservation_id = p_reservation_id AND status = 'checked_in';

        UPDATE Room rm
        INNER JOIN Reservation_Room rr ON rm.room_id = rr.room_id
        SET rm.status = 'available'
        WHERE rr.reservation_id = p_reservation_id;
    COMMIT;

    SELECT r.reservation_id, r.status AS reservation_status, r.staff_id,
           GROUP_CONCAT(CONCAT(rm.room_number, ':', rm.status) SEPARATOR ', ') AS room_statuses
    FROM Reservation r
    INNER JOIN Reservation_Room rr ON r.reservation_id = rr.reservation_id
    INNER JOIN Room rm ON rr.room_id = rm.room_id
    WHERE r.reservation_id = p_reservation_id
    GROUP BY r.reservation_id, r.status, r.staff_id;
END$$

-- SP 15: Cancel a confirmed reservation
CREATE PROCEDURE sp_cancel_reservation(IN p_reservation_id INT)
BEGIN
    UPDATE Reservation
    SET status = 'cancelled'
    WHERE reservation_id = p_reservation_id AND status = 'confirmed';

    SELECT reservation_id, status
    FROM Reservation
    WHERE reservation_id = p_reservation_id;
END$$

-- SP 16: Record a payment (triggers overpayment / cancelled check)
CREATE PROCEDURE sp_record_payment(
    IN p_reservation_id INT,
    IN p_amount DECIMAL(10,2),
    IN p_method VARCHAR(20),
    IN p_payment_date DATE
)
BEGIN
    INSERT INTO Payment (amount, method, payment_date, reservation_id)
    VALUES (p_amount, p_method, p_payment_date, p_reservation_id);

    SELECT p.payment_id, p.amount, p.method, p.payment_date,
           r.total_amount,
           (SELECT SUM(amount) FROM Payment WHERE reservation_id = p_reservation_id) AS total_paid,
           r.total_amount - (SELECT SUM(amount) FROM Payment WHERE reservation_id = p_reservation_id) AS remaining_balance
    FROM Payment p
    INNER JOIN Reservation r ON p.reservation_id = r.reservation_id
    WHERE p.payment_id = LAST_INSERT_ID();
END$$

-- SP 17: List payments for a reservation
CREATE PROCEDURE sp_get_reservation_payments(IN p_reservation_id INT)
BEGIN
    SELECT payment_id, amount, method, payment_date
    FROM Payment
    WHERE reservation_id = p_reservation_id
    ORDER BY payment_date DESC, payment_id DESC;
END$$

-- SP 18: Submit a review for a completed reservation (triggers completed check + UNIQUE 1-1)
CREATE PROCEDURE sp_submit_review(
    IN p_reservation_id INT,
    IN p_rating TINYINT,
    IN p_comment VARCHAR(500),
    IN p_review_date DATE
)
BEGIN
    INSERT INTO Review (rating, `comment`, review_date, reservation_id)
    VALUES (p_rating, p_comment, p_review_date, p_reservation_id);

    SELECT review_id, rating, `comment`, review_date, reservation_id
    FROM Review
    WHERE review_id = LAST_INSERT_ID();
END$$

-- SP 19 [5-table JOIN]: Get reviews for a hotel (or all hotels if p_hotel_id = 0)
CREATE PROCEDURE sp_get_hotel_reviews(
    IN p_hotel_id INT,
    IN p_limit INT,
    IN p_offset INT
)
BEGIN
    SELECT rv.review_id, rv.rating, rv.`comment`, rv.review_date,
           CONCAT(g.first_name, ' ', g.last_name) AS guest_name,
           h.name AS hotel_name, h.city, r.reservation_id
    FROM Review rv
    INNER JOIN Reservation r ON rv.reservation_id = r.reservation_id
    INNER JOIN Guest g ON r.guest_id = g.guest_id
    INNER JOIN Reservation_Room rr ON r.reservation_id = rr.reservation_id
    INNER JOIN Room rm ON rr.room_id = rm.room_id
    INNER JOIN Hotel h ON rm.hotel_id = h.hotel_id
    WHERE (p_hotel_id IS NULL OR p_hotel_id = 0 OR h.hotel_id = p_hotel_id)
    GROUP BY rv.review_id, rv.rating, rv.`comment`, rv.review_date,
             g.first_name, g.last_name, h.name, h.city, r.reservation_id
    ORDER BY rv.review_date DESC, rv.review_id DESC
    LIMIT p_limit OFFSET p_offset;
END$$

-- SP 20 [COMPLEX 6-table JOIN + GROUP BY + HAVING]: Hotel Performance & Revenue Analytics
CREATE PROCEDURE sp_report_hotel_performance(
    IN p_min_star TINYINT,
    IN p_limit INT,
    IN p_offset INT
)
BEGIN
    SELECT h.hotel_id,
           h.name AS hotel_name,
           h.city,
           h.star_rating,
           COUNT(DISTINCT rm.room_id) AS total_rooms,
           COUNT(DISTINCT CASE WHEN rm.status = 'occupied' THEN rm.room_id END) AS occupied_rooms,
           ROUND(100.0 * COUNT(DISTINCT CASE WHEN rm.status = 'occupied' THEN rm.room_id END)
                 / NULLIF(COUNT(DISTINCT rm.room_id), 0), 1) AS occupancy_pct,
           COUNT(DISTINCT CASE WHEN r.status <> 'cancelled' THEN r.reservation_id END) AS active_reservations,
           ROUND(COALESCE(SUM(DISTINCT CASE WHEN r.status <> 'cancelled' THEN r.total_amount ELSE 0 END), 0), 2) AS billed_revenue,
           ROUND(COALESCE(pay_agg.collected_revenue, 0), 2) AS collected_revenue,
           ROUND(COALESCE(AVG(rv.rating), 0), 2) AS avg_rating,
           COUNT(DISTINCT rv.review_id) AS review_count
    FROM Hotel h
    INNER JOIN Room rm ON h.hotel_id = rm.hotel_id
    LEFT JOIN Reservation_Room rr ON rm.room_id = rr.room_id
    LEFT JOIN Reservation r ON rr.reservation_id = r.reservation_id
    LEFT JOIN Review rv ON r.reservation_id = rv.reservation_id
    LEFT JOIN (
        SELECT rm2.hotel_id, SUM(p.amount) AS collected_revenue
        FROM Payment p
        INNER JOIN Reservation_Room rr2 ON p.reservation_id = rr2.reservation_id
        INNER JOIN Room rm2 ON rr2.room_id = rm2.room_id
        WHERE rr2.room_id = (
            SELECT MIN(rr3.room_id)
            FROM Reservation_Room rr3
            WHERE rr3.reservation_id = p.reservation_id
        )
        GROUP BY rm2.hotel_id
    ) pay_agg ON h.hotel_id = pay_agg.hotel_id
    WHERE h.star_rating >= p_min_star
    GROUP BY h.hotel_id, h.name, h.city, h.star_rating, pay_agg.collected_revenue
    HAVING COUNT(DISTINCT rm.room_id) > 0
    ORDER BY collected_revenue DESC, avg_rating DESC
    LIMIT p_limit OFFSET p_offset;
END$$

-- SP 21: Admin - Add a new hotel
CREATE PROCEDURE sp_admin_add_hotel(
    IN p_name VARCHAR(100),
    IN p_city VARCHAR(60),
    IN p_address VARCHAR(150),
    IN p_phone VARCHAR(20),
    IN p_star_rating TINYINT
)
BEGIN
    INSERT INTO Hotel (name, city, address, phone, star_rating)
    VALUES (p_name, p_city, p_address, p_phone, p_star_rating);
    SELECT LAST_INSERT_ID() AS hotel_id;
END$$

-- SP 22: Admin - Add a new service to a hotel
CREATE PROCEDURE sp_admin_add_service(
    IN p_hotel_id INT,
    IN p_service_name VARCHAR(60),
    IN p_price DECIMAL(8,2)
)
BEGIN
    INSERT INTO Service (service_name, price, hotel_id)
    VALUES (p_service_name, p_price, p_hotel_id);
    SELECT LAST_INSERT_ID() AS service_id;
END$$

DELIMITER ;
