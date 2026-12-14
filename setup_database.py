
import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "theater.db")

def setup_database():
    connection = sqlite3.connect(DB_PATH)
    connection.execute("PRAGMA foreign_keys = ON")

    connection.executescript("""
    CREATE TABLE IF NOT EXISTS VenueOwners (
        owner_id INTEGER PRIMARY KEY,
        owner_name VARCHAR(100) NOT NULL,
        email VARCHAR(100) NOT NULL UNIQUE,
        phone VARCHAR(20)
    );

    CREATE TABLE IF NOT EXISTS Venues (
        venue_id INTEGER PRIMARY KEY,
        venue_name VARCHAR(100) NOT NULL,
        capacity INTEGER NOT NULL CHECK (capacity > 0),
        rental_fee DECIMAL(10,2) NOT NULL CHECK (rental_fee >= 0.0),
        owner_id INTEGER NOT NULL,
        FOREIGN KEY (owner_id) REFERENCES VenueOwners(owner_id)
        ON UPDATE CASCADE ON DELETE RESTRICT
    );

    CREATE TABLE IF NOT EXISTS EventManagers (
        manager_id INTEGER PRIMARY KEY,
        name VARCHAR(100) NOT NULL,
        email VARCHAR(100) NOT NULL UNIQUE,
        phone VARCHAR(20)
    );

    CREATE TABLE IF NOT EXISTS Performers (
        performer_id INTEGER PRIMARY KEY,
        stage_name VARCHAR(100) NOT NULL,
        genre VARCHAR(50),
        contact_email VARCHAR(100) NOT NULL
    );

    CREATE TABLE IF NOT EXISTS Events (
        event_id INTEGER PRIMARY KEY,
        event_name VARCHAR(150) NOT NULL,
        event_date DATETIME NOT NULL,
        venue_id INTEGER NOT NULL,
        manager_id INTEGER NOT NULL,
        rebooked_from_event_id INTEGER,
        booked_by TEXT,
        venue_approval TEXT DEFAULT 'PENDING',
        manager_approval TEXT DEFAULT 'PENDING',
        FOREIGN KEY (venue_id) REFERENCES Venues(venue_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
        FOREIGN KEY (manager_id) REFERENCES EventManagers(manager_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
        FOREIGN KEY (rebooked_from_event_id) REFERENCES Events(event_id)
        ON UPDATE CASCADE ON DELETE SET NULL
    );

    CREATE TABLE IF NOT EXISTS Performances (
        event_id INTEGER NOT NULL,
        performer_id INTEGER NOT NULL,
        fee DECIMAL(10,2) NOT NULL CHECK (fee >= 0.0),
        set_order INTEGER CHECK (set_order > 0),
        PRIMARY KEY (event_id, performer_id),
        FOREIGN KEY (event_id) REFERENCES Events(event_id)
        ON UPDATE CASCADE ON DELETE CASCADE,
        FOREIGN KEY (performer_id) REFERENCES Performers(performer_id)
        ON UPDATE CASCADE ON DELETE RESTRICT
    );

    CREATE TABLE IF NOT EXISTS TicketTypes (
        ticket_type_id INTEGER PRIMARY KEY,
        event_id INTEGER NOT NULL,
        category VARCHAR(50) NOT NULL,
        price DECIMAL(10,2) NOT NULL CHECK (price >= 0.0),
        qty_available INTEGER NOT NULL CHECK (qty_available >= 0),
        UNIQUE (event_id, category),
        FOREIGN KEY (event_id) REFERENCES Events(event_id)
        ON UPDATE CASCADE ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS TicketSales (
        sale_id INTEGER PRIMARY KEY,
        customer_name VARCHAR(100) NOT NULL,
        sale_date DATETIME DEFAULT CURRENT_TIMESTAMP,
        total_amount DECIMAL(10,2) NOT NULL DEFAULT 0.0
        CHECK (total_amount >= 0.0),
        cardholder_name TEXT,
        card_last4 TEXT,
        card_exp_month INTEGER,
        card_exp_year INTEGER,
        payment_status TEXT
    );

    CREATE TABLE IF NOT EXISTS SaleItems (
        sale_id INTEGER NOT NULL,
        ticket_type_id INTEGER NOT NULL,
        quantity INTEGER NOT NULL CHECK (quantity > 0),
        unit_price DECIMAL(10,2) NOT NULL CHECK (unit_price >= 0.0),
        PRIMARY KEY (sale_id, ticket_type_id),
        FOREIGN KEY (sale_id) REFERENCES TicketSales(sale_id)
        ON UPDATE CASCADE ON DELETE CASCADE,
        FOREIGN KEY (ticket_type_id) REFERENCES TicketTypes(ticket_type_id)
        ON UPDATE CASCADE ON DELETE RESTRICT
    );
    """)

    connection.commit()
    connection.close()

    print("Database tables created successfully!")


if __name__ == "__main__":
    setup_database()
