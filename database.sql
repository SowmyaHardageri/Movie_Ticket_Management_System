CREATE TABLE Users (
user_id INT PRIMARY KEY AUTO_INCREMENT,
name VARCHAR(100) NOT NULL,
email VARCHAR(100) UNIQUE NOT NULL,
phone VARCHAR(20) UNIQUE NOT NULL,
password_hash VARCHAR(255) NOT NULL,
signup_date DATETIME DEFAULT CURRENT_TIMESTAMP -- Default constraint
);

CREATE TABLE Theatres (
theatre_id INT PRIMARY KEY AUTO_INCREMENT,
name VARCHAR(100) UNIQUE NOT NULL, -- Name must be unique
location VARCHAR(255) NOT NULL,
total_screens INT NOT NULL,
contact_phone VARCHAR(20) NOT NULL
);

CREATE TABLE Movies (
movie_id INT PRIMARY KEY AUTO_INCREMENT,
title VARCHAR(255) UNIQUE NOT NULL, -- Title must be unique
genre VARCHAR(50) NOT NULL,
duration INT NOT NULL, -- Duration in minutes
language VARCHAR(50) NOT NULL,
release_date DATE NOT NULL,
is_3d BOOLEAN DEFAULT FALSE, -- Default constraint
-- Check constraint to ensure duration is at least 60 minutes
CONSTRAINT chk_movie_duration CHECK (duration >= 60)
);

CREATE TABLE Screens (
screen_id INT PRIMARY KEY AUTO_INCREMENT,
theatre_id INT NOT NULL,
screen_number INT NOT NULL,
capacity INT NOT NULL,
projection_type VARCHAR(50) DEFAULT '2D',
FOREIGN KEY (theatre_id) REFERENCES Theatres(theatre_id)
ON DELETE CASCADE -- If a Theatre is deleted, its Screens are deleted
ON UPDATE CASCADE
);

CREATE TABLE Seats (
seat_id INT PRIMARY KEY AUTO_INCREMENT,
screen_id INT NOT NULL,
seat_number VARCHAR(10) NOT NULL,
seat_type VARCHAR(50) NOT NULL,
is_accessible BOOLEAN DEFAULT FALSE,
FOREIGN KEY (screen_id) REFERENCES Screens(screen_id)
ON DELETE CASCADE -- If a Screen is deleted, its Seats are deleted
ON UPDATE CASCADE,
UNIQUE KEY (screen_id, seat_number) -- Seat number is unique per screen
);

CREATE TABLE Shows (
show_id INT PRIMARY KEY AUTO_INCREMENT,
movie_id INT NOT NULL,
screen_id INT NOT NULL,
show_date DATE NOT NULL,
show_time TIME NOT NULL,
price DECIMAL(10, 2) NOT NULL,
-- Check constraint to ensure ticket price is positive
CONSTRAINT chk_show_price CHECK (price > 0.00),
FOREIGN KEY (movie_id) REFERENCES Movies(movie_id)
ON DELETE CASCADE -- If a Movie is deleted, all its Shows are deleted
ON UPDATE CASCADE,
FOREIGN KEY (screen_id) REFERENCES Screens(screen_id)
ON DELETE CASCADE -- If a Screen is deleted, all its Shows are deleted
ON UPDATE CASCADE
);

CREATE TABLE Bookings (
booking_id INT PRIMARY KEY AUTO_INCREMENT,
user_id INT NULL, -- Can be NULL if user is deleted (to retain history)
show_id INT NOT NULL,
booking_date DATETIME DEFAULT CURRENT_TIMESTAMP,
status ENUM('Confirmed', 'Pending', 'Cancelled', 'Failed') NOT NULL,
FOREIGN KEY (user_id) REFERENCES Users(user_id)
ON DELETE SET NULL -- If a User is deleted, set user_id to NULL in Bookings
ON UPDATE CASCADE,
FOREIGN KEY (show_id) REFERENCES Shows(show_id)
ON DELETE CASCADE -- If a Show is cancelled/deleted, all Bookings for it are deleted
ON UPDATE CASCADE
);

CREATE TABLE Payments (
payment_id INT PRIMARY KEY AUTO_INCREMENT,
booking_id INT UNIQUE NOT NULL, -- 1:1 relationship with Booking
amount DECIMAL(10, 2) NOT NULL,
payment_date DATETIME DEFAULT CURRENT_TIMESTAMP,
payment_method VARCHAR(50) NOT NULL,
status ENUM('Completed', 'Failed', 'Refunded') NOT NULL,
FOREIGN KEY (booking_id) REFERENCES Bookings(booking_id)
ON DELETE CASCADE -- If a Booking is deleted, its Payment record is deleted
ON UPDATE CASCADE
);

CREATE TABLE Booking_Seats (
booking_seat_id INT PRIMARY KEY AUTO_INCREMENT,
booking_id INT NOT NULL,
seat_id INT NOT NULL,
price_at_booking DECIMAL(10, 2) NOT NULL,
created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
FOREIGN KEY (booking_id) REFERENCES Bookings(booking_id)
ON DELETE CASCADE -- If a Booking is deleted, its seat reservations are deleted
ON UPDATE CASCADE,
FOREIGN KEY (seat_id) REFERENCES Seats(seat_id)
ON DELETE RESTRICT -- Seats cannot be deleted if referenced in a booking (safer approach)
ON UPDATE CASCADE,
UNIQUE KEY (booking_id, seat_id) -- A seat can only be part of a booking once
);

INSERT INTO Users (name, email, phone, password_hash)
VALUES
('Alice Johnson', 'alice.j@example.com', '1234567890', 'hash_alice123'), -- user_id = 1
('Bob Smith', 'bob.s@example.com', '0987654321', 'hash_bob456'),       -- user_id = 2
('Charlie Davis', 'charlie.d@example.com', '1122334455', 'hash_carlie789'), -- user_id = 3
('Diana Prince', 'diana.p@example.com', '6677889900', 'hash_diana101'),    -- user_id = 4
('Eve Adams', 'eve.a@example.com', '0099887766', 'hash_eve202');          -- user_id = 5

INSERT INTO Theatres (name, location, total_screens, contact_phone)
VALUES
('CineMax Grand', '123 Downtown St, City A', 5, '555-1001'),  -- theatre_id = 1
('Starplex Plaza', '45 Main Rd, Suburb B', 3, '555-2002'),   -- theatre_id = 2
('Galaxy Screenings', 'Mall Road, Center City', 8, '555-3003'), -- theatre_id = 3
('Vintage Vista', 'Old Town Square, City A', 2, '555-4004'),  -- theatre_id = 4
('The Premier Hall', 'Business Park 7, Suburb B', 4, '555-5005'); -- theatre_id = 5

INSERT INTO Movies (title, genre, duration, language, release_date, is_3d)
VALUES
('The Cosmic Wanderer', 'Sci-Fi', 150, 'English', '2025-11-20', TRUE),  -- movie_id = 1
('Rhythms of India', 'Musical', 135, 'Hindi', '2025-12-05', FALSE),     -- movie_id = 2
('Shadow of the King', 'Action', 110, 'English', '2025-11-15', FALSE),  -- movie_id = 3
('Lost in Translation (2025)', 'Drama', 98, 'Japanese', '2025-12-10', FALSE), -- movie_id = 4
('Future Shock', 'Sci-Fi', 145, 'English', '2025-11-25', TRUE);           -- movie_id = 5

INSERT INTO Screens (theatre_id, screen_number, capacity, projection_type)
VALUES
(1, 1, 150, 'IMAX'),  -- screen_id = 1 (T1)
(1, 2, 80, '3D'),     -- screen_id = 2 (T1)
(3, 1, 200, 'Standard'), -- screen_id = 3 (T3)
(4, 1, 50, 'Vintage'),  -- screen_id = 4 (T4)
(5, 4, 120, 'Dolby');  -- screen_id = 5 (T5)

INSERT INTO Seats (screen_id, seat_number, seat_type, is_accessible)
VALUES
(1, 'A1', 'Standard', FALSE), -- seat_id = 1
(1, 'A2', 'Standard', FALSE), -- seat_id = 2
(1, 'B1', 'Premium', FALSE),  -- seat_id = 3
(1, 'W1', 'Accessible', TRUE), -- seat_id = 4
(1, 'G5', 'Standard', FALSE); -- seat_id = 5

INSERT INTO Shows (movie_id, screen_id, show_date, show_time, price)
VALUES
(1, 1, '2025-11-20', '19:00:00', 350.00), -- show_id = 1 (Cosmic Wanderer, IMAX)
(3, 2, '2025-11-20', '16:00:00', 250.00), -- show_id = 2 (Shadow of the King, 3D)
(2, 3, '2025-12-05', '11:00:00', 180.00), -- show_id = 3 (Rhythms of India, Standard)
(5, 5, '2025-11-25', '21:30:00', 300.00), -- show_id = 4 (Future Shock, Dolby)
(1, 1, '2025-11-21', '10:00:00', 200.00); -- show_id = 5 (Cosmic Wanderer, IMAX)

INSERT INTO Bookings (user_id, show_id, status)
VALUES
(1, 1, 'Confirmed'), -- booking_id = 1 (Alice for Show 1)
(2, 2, 'Confirmed'), -- booking_id = 2 (Bob for Show 2)
(3, 3, 'Pending'),   -- booking_id = 3 (Charlie for Show 3)
(4, 4, 'Confirmed'), -- booking_id = 4 (Diana for Show 4)
(5, 5, 'Failed');    -- booking_id = 5 (Eve for Show 5)

INSERT INTO Payments (booking_id, amount, payment_method, status)
VALUES
(1, 700.00, 'Card', 'Completed'),
(2, 500.00, 'UPI', 'Completed'),
(3, 360.00, 'Card', 'Completed'), 
(4, 600.00, 'Net Banking', 'Completed'),
(5, 400.00, 'UPI', 'Failed');

INSERT INTO Booking_Seats (booking_id, seat_id, price_at_booking)
VALUES
(1, 1, 350.00), -- Booking 1 (Alice) takes seat 1
(1, 2, 350.00), -- Booking 1 (Alice) takes seat 2
(2, 3, 250.00), -- Booking 2 (Bob) takes seat 3
(4, 4, 300.00), -- Booking 4 (Diana) takes seat 4
(4, 5, 300.00); -- Booking 4 (Diana) takes seat 5

-- Retrieve all 3D movies
SELECT
title,
genre,
duration
FROM
Movies
WHERE
is_3d = TRUE;

-- Add a new user
INSERT INTO Users (name, email, phone, password_hash)
VALUES
('Frank Green', 'frank.g@example.com', '1231231234', 'hash_frank303');
SELECT * FROM Users;

-- Update the ticket price for show_id 1
UPDATE
Shows
SET
price = price + 50.00
WHERE
show_id = 1;
SELECT * FROM Shows;

-- Delete the user with user_id 5
DELETE FROM
Users
WHERE
user_id = 5;
SELECT * FROM Users;

-- Create a new table for loyalty points
CREATE TABLE Loyalty_Points (
point_id INT PRIMARY KEY AUTO_INCREMENT,
user_id INT UNIQUE NOT NULL,
current_points INT DEFAULT 0,
last_updated DATETIME DEFAULT CURRENT_TIMESTAMP,
FOREIGN KEY (user_id) REFERENCES Users(user_id)
ON DELETE CASCADE
ON UPDATE CASCADE
);

SHOW TABLES;

-- Add a new column to the Users table
ALTER TABLE Users
ADD COLUMN admin_access BOOLEAN DEFAULT FALSE AFTER password_hash;
SELECT * FROM Users;

-- Rename the Theatres table
RENAME TABLE Theatres TO Cinemas;

SHOW TABLES;

-- Remove ALL data rows from Payments, keeping the table structure
TRUNCATE TABLE Payments;
SELECT * FROM Payments;

-- Delete the entire Loyalty_Points table and all its data
DROP TABLE Loyalty_Points;

SHOW TABLES;

-- Re-inserting the 5 rows of data into the Payments table
INSERT INTO Payments (booking_id, amount, payment_method, status)
VALUES
(1, 700.00, 'Card', 'Completed'),
(2, 500.00, 'UPI', 'Completed'),
(3, 360.00, 'Card', 'Completed'), -- Using 'Completed' to fix the previous ENUM error
(4, 600.00, 'Net Banking', 'Completed'),
(5, 400.00, 'UPI', 'Failed');



--Triggers, Stored Procedures and Functions
USE dbms;

-- 1. Add column to track booked seats (needed for Trigger 1)
ALTER TABLE Shows
ADD COLUMN seats_booked INT NOT NULL DEFAULT 0;

-- 2. Add an ENUM value to Payments Status (needed for a cleaner workflow)
-- This allows 'Pending' status which is useful before confirming a booking
ALTER TABLE Payments
MODIFY COLUMN status ENUM('Completed', 'Failed', 'Refunded', 'Pending') NOT NULL
;

DESCRIBE Shows;

DESCRIBE Payments;

--Trigger 1:
DELIMITER //
-- 2. Define the trigger using the new delimiter
CREATE TRIGGER after_booking_seat_insert
AFTER INSERT ON Booking_Seats
FOR EACH ROW
BEGIN
-- Increment the seats_booked count for the corresponding show
UPDATE Shows
SET seats_booked = seats_booked + 1
WHERE show_id = (
SELECT show_id
FROM Bookings
WHERE booking_id = NEW.booking_id
); -- This internal semicolon is now ignored as a final statement ender
END // -- The trigger ends here with the new delimiter
-- 3. Reset the delimiter back to the default semicolon (;)
DELIMITER ;

SHOW TRIGGERS;

-- 1. Check the initial seat count for show_id 1
SELECT
show_id,
seats_booked
FROM
Shows
WHERE
show_id = 1;

-- Check the first few seat IDs available in the Seats table
SELECT seat_id, seat_number, screen_id
FROM Seats
LIMIT 5;

INSERT INTO Booking_Seats (booking_id, seat_id, price_at_booking)
VALUES (1, 3, 150.00);

-- 4. Check the seat count again to verify the increment (it should now be 1)
SELECT show_id, seats_booked
FROM Shows
WHERE show_id = 1;

-- Delete the seat (booking_id=1, seat_id=3)
DELETE FROM Booking_Seats
WHERE booking_id = 1 AND seat_id = 3;

-- Check the count again (should be 0)
SELECT show_id, seats_booked
FROM Shows
WHERE show_id = 1;

-- Trigger 2:
SELECT show_id, seats_booked FROM Shows;

SELECT * FROM Booking_Seats;

DELETE FROM Booking_Seats
WHERE booking_id = 1
LIMIT 1;

SELECT show_id, seats_booked FROM Shows;

--Trigger 3:
SELECT NOW();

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

INSERT INTO Shows (movie_id, screen_id, show_date, show_time, price)
VALUES (1, 1, CURDATE(), ADDTIME(CURTIME(), '00:10:00'), 300.00);

INSERT INTO Shows (movie_id, screen_id, show_date, show_time, price)
VALUES (1, 1, CURDATE(), ADDTIME(CURTIME(), '00:40:00'), 300.00);

--Trigger 4:
-- Before: Check show capacity and current seat bookings
SELECT
    s.show_id,
    sc.capacity AS screen_capacity,
    COUNT(bs.booking_seat_id) AS seats_booked
FROM Shows s
JOIN Screens sc ON s.screen_id = sc.screen_id
LEFT JOIN Bookings b ON s.show_id = b.show_id
LEFT JOIN Booking_Seats bs ON b.booking_id = bs.booking_id
GROUP BY s.show_id, sc.capacity;

--Trigger Command
DELIMITER $$
CREATE TRIGGER check_show_capacity_before_booking
    BEFORE INSERT ON Booking_Seats
    FOR EACH ROW
    BEGIN
        DECLARE show_capacity INT;
        DECLARE seats_currently_booked INT;

        -- Get the screen capacity for this booking
        SELECT S.capacity
        INTO show_capacity
        FROM Screens S
        JOIN Shows Sh ON S.screen_id = Sh.screen_id
        JOIN Bookings B ON Sh.show_id = B.show_id
        WHERE B.booking_id = NEW.booking_id;

        -- Count how many seats are already booked for the same show
        SELECT COUNT(*)
        INTO seats_currently_booked
        FROM Booking_Seats BS
        JOIN Bookings B ON BS.booking_id = B.booking_id
        WHERE B.show_id = (SELECT show_id FROM Bookings WHERE booking_id = NEW.booking_id);

        -- Prevent inserting if capacity reached
        IF seats_currently_booked >= show_capacity THEN
            SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Error: Cannot book seat. Screen capacity for this show has been reached.';
        END IF;
    END$$
DELIMITER ;

--After Command:
SELECT screen_id, capacity FROM Screens;

UPDATE Screens SET capacity = 2 WHERE screen_id = 1;

SELECT screen_id, capacity FROM Screens;

-- Insert new booking seat (simulate 3rd seat for same show)
INSERT INTO Booking_Seats (booking_id, seat_id, price_at_booking)
VALUES (1, 5, 350.00);

UPDATE Screens
SET capacity = 150
WHERE screen_id = 1;

--Stored Procedure 1:
--Check booking and payment status before cancellation
SELECT * FROM Bookings WHERE booking_id = 1;

SELECT * FROM Payments WHERE booking_id = 1;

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

--Verify
SELECT * FROM Bookings WHERE booking_id = 1;

SELECT * FROM Payments WHERE booking_id = 1;

--Stored Procedure 2:
--Before update
SELECT * FROM Movies WHERE movie_id = 3;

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

--Execute procedure
CALL UpdateMovieLanguage(3, 'Tamil');

--Verify
SELECT * FROM Movies WHERE movie_id = 3;

SHOW PROCEDURE STATUS WHERE Db = 'dbms'; 

--Function 1:
-- Check revenue data
SELECT m.movie_id, m.title, SUM(p.amount) AS total_revenue
FROM Payments p
JOIN Bookings b ON b.booking_id = p.booking_id
JOIN Shows s ON s.show_id = b.show_id
JOIN Movies m ON m.movie_id = s.movie_id
GROUP BY m.movie_id;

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

SELECT CalculateMovieRevenue(3) AS Shadow_of_King_Revenue;

--Function 2:
--Check theatre and user data
SELECT * FROM Cinemas;
SELECT * FROM Users;

DELIMITER $$
CREATE FUNCTION GetTheatreAdminEmail(in_theatre_id INT)
RETURNS VARCHAR(100)
DETERMINISTIC
BEGIN
    DECLARE email_addr VARCHAR(100);

    SELECT email INTO email_addr
    FROM Users
    ORDER BY user_id
    LIMIT 1;

    RETURN email_addr;
END$$
DELIMITER ;

SELECT GetTheatreAdminEmail(1);

SHOW FUNCTION STATUS WHERE Db = 'dbms';  



