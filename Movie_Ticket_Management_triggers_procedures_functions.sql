
-- =====================================
-- MOVIE TICKET MANAGEMENT SYSTEM
-- Triggers, Procedures, and Functions
-- =====================================

-- Ensure you're using the correct database
USE dbms;

-- =====================================
-- TRIGGERS
-- =====================================

-- Trigger 1: after_booking_seat_insert
DELIMITER $$
CREATE TRIGGER after_booking_seat_insert
AFTER INSERT ON Booking_Seats
FOR EACH ROW
BEGIN
    UPDATE Shows
    SET seats_booked = COALESCE(seats_booked, 0) + 1
    WHERE show_id = (
        SELECT show_id FROM Bookings WHERE booking_id = NEW.booking_id
    );
END$$
DELIMITER ;

-- Trigger 2: after_booking_seat_delete
DELIMITER $$
CREATE TRIGGER after_booking_seat_delete
AFTER DELETE ON Booking_Seats
FOR EACH ROW
BEGIN
    UPDATE Shows
    SET seats_booked = seats_booked - 1
    WHERE show_id = (
        SELECT show_id FROM Bookings WHERE booking_id = OLD.booking_id
    );
END$$
DELIMITER ;

-- Trigger 3: check_show_time_integrity
DELIMITER $$
CREATE TRIGGER check_show_time_integrity
BEFORE INSERT ON Shows
FOR EACH ROW
BEGIN
    IF NEW.show_date < CURDATE() OR 
       (NEW.show_date = CURDATE() AND NEW.show_time < ADDTIME(CURTIME(), '00:30:00')) THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Show time must be at least 30 minutes from now.';
    END IF;
END$$
DELIMITER ;

-- =====================================
-- STORED PROCEDURES
-- =====================================

-- Procedure 1: ProcessBookingCancellation
DELIMITER $$
CREATE PROCEDURE ProcessBookingCancellation(IN in_booking_id INT)
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Cancellation failed due to an internal error.';
    END;

    START TRANSACTION;

    UPDATE Bookings
    SET status = 'Cancelled'
    WHERE booking_id = in_booking_id;

    UPDATE Payments
    SET status = 'Refunded'
    WHERE booking_id = in_booking_id;

    DELETE FROM Booking_Seats
    WHERE booking_id = in_booking_id;

    COMMIT;
END$$
DELIMITER ;

-- Procedure 2: UpdateMovieLanguage
DELIMITER $$
CREATE PROCEDURE UpdateMovieLanguage(IN in_movie_id INT, IN new_language VARCHAR(50))
BEGIN
    START TRANSACTION;

    UPDATE Movies
    SET language = new_language,
        release_date = CURDATE()
    WHERE movie_id = in_movie_id;

    COMMIT;
END$$
DELIMITER ;

-- =====================================
-- FUNCTIONS
-- =====================================

-- Function 1: CalculateMovieRevenue
DELIMITER $$
CREATE FUNCTION CalculateMovieRevenue(in_movie_id INT)
RETURNS DECIMAL(10,2)
DETERMINISTIC
BEGIN
    DECLARE total DECIMAL(10,2);
    SELECT COALESCE(SUM(p.amount), 0)
    INTO total
    FROM Payments p
    JOIN Bookings b ON b.booking_id = p.booking_id
    JOIN Shows s ON s.show_id = b.show_id
    WHERE s.movie_id = in_movie_id AND p.status = 'Completed';
    RETURN total;
END$$
DELIMITER ;

-- Function 2: GetTheatreAdminEmail
DELIMITER $$
CREATE FUNCTION GetTheatreAdminEmail(in_theatre_id INT)
RETURNS VARCHAR(100)
DETERMINISTIC
BEGIN
    DECLARE loc VARCHAR(255);
    DECLARE email_addr VARCHAR(100);

    SELECT location INTO loc FROM Cinemas WHERE theatre_id = in_theatre_id;

    SELECT email INTO email_addr
    FROM Users
    WHERE email LIKE CONCAT('%', SUBSTRING_INDEX(loc, ' ', 1), '%')
    LIMIT 1;

    RETURN email_addr;
END$$
DELIMITER ;

-- =====================================
-- VERIFICATION COMMANDS
-- =====================================
SHOW TRIGGERS;
SHOW PROCEDURE STATUS WHERE Db = 'dbms';
SHOW FUNCTION STATUS WHERE Db = 'dbms';
