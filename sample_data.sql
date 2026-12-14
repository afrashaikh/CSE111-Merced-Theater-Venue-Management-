INSERT INTO VenueOwners (owner_id, owner_name, email, phone) VALUES
(1, 'Merced Community Arts', 'arts@merced.org', '209-555-0101'),
(2, 'Central Valley Events', 'events@centralvalley.com', '209-555-0102'),
(3, 'UC Merced Facilities', 'facilities@ucmerced.edu', '209-555-0103');

INSERT INTO Venues (venue_id, venue_name, capacity, rental_fee, owner_id) VALUES
(1, 'Merced Theater', 500, 1200.00, 1),
(2, 'Merced Community Hall', 300, 800.00, 3),
(3, 'Central Valley Auditorium', 750, 1800.00, 2),
(4, 'Sierra Hall', 400, 1000.00, 1),
(5, 'Bobcat Performing Arts Center', 250, 600.00, 3);

INSERT INTO EventManagers (manager_id, name, email, phone) VALUES
(1, 'Jordan Lee', 'jordan@example.com', '209-555-0201'),
(2, 'Taylor Morgan', 'taylor@example.com', '209-555-0202'),
(3, 'Alex Rivera', 'alex@example.com', '209-555-0203'),
(4, 'Sam Carter', 'sam@example.com', '209-555-0204');

INSERT INTO Performers (performer_id, stage_name, genre, contact_email) VALUES
(1, 'The Golden Notes', 'Jazz', 'goldennotes@example.com'),
(2, 'Valley Lights', 'Pop', 'valleylights@example.com'),
(3, 'Echo Avenue', 'Rock', 'echoavenue@example.com'),
(4, 'Rhythm Collective', 'R&B', 'rhythm@example.com'),
(5, 'Midnight Strings', 'Classical', 'midnightstrings@example.com'),
(6, 'Desert Bloom', 'Indie', 'desertbloom@example.com'),
(7, 'The Starlights', 'Pop', 'starlights@example.com'),
(8, 'West Coast Groove', 'Hip-Hop', 'westcoast@example.com');

INSERT INTO Events (event_id, event_name, event_date, venue_id, manager_id, rebooked_from_event_id) VALUES
(1, 'Jazz Under the Stars', '2026-12-15 19:00:00', 1, 1, NULL),
(2, 'Winter Music Festival', '2026-12-18 18:00:00', 3, 2, NULL),
(3, 'Acoustic Nights', '2026-12-20 19:30:00', 2, 3, NULL),
(4, 'Comedy and Music Night', '2026-12-22 19:00:00', 4, 1, NULL),
(5, 'Holiday Concert', '2026-12-25 18:00:00', 1, 4, NULL),
(6, 'Classical Evening', '2027-01-10 19:00:00', 5, 2, NULL),
(7, 'Indie Music Showcase', '2027-01-15 19:30:00', 2, 3, NULL),
(8, 'R&B Live', '2027-01-20 20:00:00', 3, 4, NULL),
(9, 'Pop Night', '2027-02-05 19:00:00', 4, 1, NULL),
(10, 'Rock the Valley', '2027-02-12 19:00:00', 1, 2, NULL),
(11, 'Spring Arts Festival', '2027-03-10 17:00:00', 5, 3, NULL),
(12, 'Summer Music Preview', '2027-04-15 18:00:00', 3, 4, NULL);

INSERT INTO Performances (event_id, performer_id, fee, set_order) VALUES
(1, 1, 500.00, 1),
(1, 5, 300.00, 2),
(2, 2, 700.00, 1),
(2, 7, 600.00, 2),
(3, 6, 400.00, 1),
(3, 1, 350.00, 2),
(4, 3, 500.00, 1),
(5, 2, 800.00, 1),
(5, 5, 450.00, 2),
(6, 5, 900.00, 1),
(7, 6, 500.00, 1),
(7, 8, 650.00, 2),
(8, 4, 750.00, 1),
(9, 7, 700.00, 1),
(10, 3, 850.00, 1),
(11, 1, 500.00, 1),
(11, 4, 600.00, 2),
(12, 2, 700.00, 1);

INSERT INTO TicketTypes (ticket_type_id, event_id, category, price, qty_available) VALUES
(1, 1, 'General Admission', 25.00, 100),
(2, 1, 'VIP', 50.00, 30),
(3, 2, 'General Admission', 35.00, 150),
(4, 2, 'VIP', 75.00, 40),
(5, 3, 'General Admission', 20.00, 100),
(6, 3, 'VIP', 40.00, 25),
(7, 4, 'General Admission', 30.00, 120),
(8, 5, 'General Admission', 40.00, 200),
(9, 5, 'VIP', 85.00, 50),
(10, 6, 'General Admission', 45.00, 100),
(11, 7, 'General Admission', 25.00, 100),
(12, 7, 'VIP', 55.00, 30),
(13, 8, 'General Admission', 35.00, 120),
(14, 9, 'General Admission', 30.00, 150),
(15, 10, 'General Admission', 40.00, 200),
(16, 11, 'General Admission', 25.00, 100),
(17, 12, 'General Admission', 30.00, 150),
(19, 1, 'Student', 15.00, 50),
(20, 2, 'Student', 20.00, 50),
(21, 5, 'Student', 30.00, 150);

INSERT INTO TicketSales (sale_id, customer_name, sale_date, total_amount) VALUES
(1, 'Jamie Smith', '2026-12-01', 50.00),
(2, 'Morgan Lee', '2026-12-02', 75.00),
(3, 'Taylor Brown', '2026-12-03', 40.00),
(4, 'Jordan Davis', '2026-12-04', 100.00),
(5, 'Alex Johnson', '2026-12-05', 85.00),
(6, 'Casey Wilson', '2026-12-06', 30.00),
(7, 'Riley Martinez', '2026-12-07', 60.00),
(8, 'Sam Anderson', '2026-12-08', 45.00),
(9, 'Chris Taylor', '2026-12-09', 90.00),
(10, 'Avery Thomas', '2026-12-10', 120.00),
(11, 'Drew White', '2026-12-11', 55.00),
(12, 'Parker Hall', '2026-12-12', 70.00),
(13, 'Quinn Lewis', '2026-12-13', 35.00),
(14, 'Robin Clark', '2026-12-14', 80.00),
(15, 'Cameron Young', '2026-12-15', 65.00),
(16, 'Skyler King', '2026-12-16', 40.00),
(17, 'Reese Scott', '2026-12-17', 95.00);

INSERT INTO SaleItems (sale_id, ticket_type_id, quantity, unit_price) VALUES
(1, 1, 2, 25.00),
(2, 4, 1, 75.00),
(3, 5, 2, 20.00),
(4, 8, 2, 40.00),
(5, 9, 1, 85.00),
(6, 7, 1, 30.00),
(7, 3, 1, 35.00),
(8, 11, 1, 25.00),
(9, 13, 2, 35.00),
(10, 15, 3, 40.00),
(11, 16, 2, 25.00),
(12, 17, 2, 30.00),
(13, 14, 1, 30.00),
(14, 2, 1, 50.00),
(15, 10, 1, 45.00),
(16, 19, 2, 15.00),
(17, 20, 2, 20.00);

-- Existing sample events count as fully approved and owned by their manager
UPDATE Events
SET venue_approval = 'APPROVED',
    manager_approval = 'APPROVED',
    booked_by = (SELECT name FROM EventManagers
                 WHERE EventManagers.manager_id = Events.manager_id);

-- Simulated payment details for the sample sales
UPDATE TicketSales
SET cardholder_name = customer_name,
    card_last4 = printf('%04d', 1000 + sale_id),
    card_exp_month = 12,
    card_exp_year = 2029,
    payment_status = 'SIMULATED';