
import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "theater.db")


# Connect to database
def connect_db():
    connection = sqlite3.connect(DB_PATH)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


# 1. View Events
def view_events():
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT Events.event_id, Events.event_name, Events.event_date,
               Venues.venue_name, EventManagers.name
        FROM Events
        JOIN Venues ON Events.venue_id = Venues.venue_id
        JOIN EventManagers ON Events.manager_id = EventManagers.manager_id
        ORDER BY Events.event_date
    """)

    events = cursor.fetchall()

    print("\n========== EVENTS ==========")

    if not events:
        print("No events found.")
    else:
        for event in events:
            print(f"""
Event ID: {event[0]}
Name: {event[1]}
Date: {event[2]}
Venue: {event[3]}
Manager: {event[4]}
-----------------------------""")

    connection.close()


# 2. View Venues
def view_venues():
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT Venues.venue_id, Venues.venue_name, Venues.capacity,
               Venues.rental_fee, VenueOwners.owner_name
        FROM Venues
        JOIN VenueOwners ON Venues.owner_id = VenueOwners.owner_id
        ORDER BY Venues.venue_id
    """)

    venues = cursor.fetchall()

    print("\n========== VENUES ==========")

    for venue in venues:
        print(f"""
Venue ID: {venue[0]}
Name: {venue[1]}
Capacity: {venue[2]}
Rental Fee: ${venue[3]:.2f}
Owner: {venue[4]}
-----------------------------""")

    connection.close()


# 3. View Performers
def view_performers():
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT performer_id, stage_name, genre, contact_email
        FROM Performers
        ORDER BY stage_name
    """)

    performers = cursor.fetchall()

    print("\n======== PERFORMERS ========")

    for performer in performers:
        print(f"""
Performer ID: {performer[0]}
Stage Name: {performer[1]}
Genre: {performer[2]}
Email: {performer[3]}
-----------------------------""")

    connection.close()


# 4. Check Venue Availability
def check_venue_availability():
    event_date = input("Enter event date (YYYY-MM-DD): ").strip()

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT venue_id, venue_name, capacity, rental_fee
        FROM Venues
        WHERE venue_id NOT IN (
            SELECT venue_id
            FROM Events
            WHERE date(event_date) = date(?)
        )
        ORDER BY venue_id
    """, (event_date,))

    venues = cursor.fetchall()

    print(f"\nAvailable venues for {event_date}:")

    if not venues:
        print("No venues are available on this date.")
    else:
        for venue in venues:
            print(
                f"ID: {venue[0]} | {venue[1]} | "
                f"Capacity: {venue[2]} | Rental: ${venue[3]:.2f}"
            )

    connection.close()


# 5. Create an Event
def create_event():
    print("\n========== CREATE EVENT ==========")

    event_name = input("Enter event name: ").strip()
    event_date = input("Enter event date and time (YYYY-MM-DD HH:MM:SS): ").strip()

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("SELECT venue_id, venue_name FROM Venues")
    venues = cursor.fetchall()

    print("\nAvailable venues:")
    for venue in venues:
        print(f"{venue[0]}. {venue[1]}")

    try:
        venue_id = int(input("Choose venue ID: "))

        cursor.execute("SELECT manager_id, name FROM EventManagers")
        managers = cursor.fetchall()

        print("\nAvailable managers:")
        for manager in managers:
            print(f"{manager[0]}. {manager[1]}")

        manager_id = int(input("Choose manager ID: "))

        cursor.execute("""
            SELECT COUNT(*)
            FROM Events
            WHERE venue_id = ?
            AND date(event_date) = date(?)
        """, (venue_id, event_date))

        if cursor.fetchone()[0] > 0:
            print("That venue is already booked on this date.")
        else:
            cursor.execute("""
                INSERT INTO Events
                    (event_name, event_date, venue_id, manager_id)
                VALUES (?, ?, ?, ?)
            """, (event_name, event_date, venue_id, manager_id))

            event_id = cursor.lastrowid

            # Create default ticket types for the new event
            cursor.execute("""
                INSERT INTO TicketTypes
                    (event_id, category, price, qty_available)
                VALUES (?, ?, ?, ?)
            """, (event_id, "General Admission", 30.00, 100))

            cursor.execute("""
                INSERT INTO TicketTypes
                    (event_id, category, price, qty_available)
                VALUES (?, ?, ?, ?)
            """, (event_id, "VIP", 60.00, 30))

            connection.commit()
            print("Event created successfully!")
            print("Default General Admission and VIP tickets were added.")            

    except ValueError:
        print("Please enter valid numeric IDs.")
    except sqlite3.Error as error:
        print("Could not create event:", error)

    connection.close()


# 6. Sell Tickets
def sell_tickets():
    print("\n========== SELL TICKETS ==========")

    connection = connect_db()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT event_id, event_name
            FROM Events
            ORDER BY event_date
        """)

        events = cursor.fetchall()

        print("\nAvailable events:")
        for event in events:
            print(f"{event[0]}. {event[1]}")

        event_id = int(input("Choose event ID: "))

        cursor.execute("""
            SELECT ticket_type_id, category, price, qty_available
            FROM TicketTypes
            WHERE event_id = ?
        """, (event_id,))

        ticket_types = cursor.fetchall()

        if not ticket_types:
            print("No ticket types available for this event.")
            connection.close()
            return

        print("\nAvailable tickets:")
        for ticket in ticket_types:
            print(
                f"ID: {ticket[0]} | {ticket[1]} | "
                f"${ticket[2]:.2f} | Available: {ticket[3]}"
            )

        ticket_type_id = int(input("Choose ticket type ID: "))
        quantity = int(input("Enter quantity: "))
        customer_name = input("Enter customer name: ").strip()

        cursor.execute("""
            SELECT event_id, price, qty_available
            FROM TicketTypes
            WHERE ticket_type_id = ?
        """, (ticket_type_id,))

        ticket = cursor.fetchone()

        if ticket is None or ticket[0] != event_id:
            print("Invalid ticket type for this event.")
        elif quantity <= 0:
            print("Quantity must be greater than zero.")
        elif quantity > ticket[2]:
            print("Not enough tickets available.")
        elif not customer_name:
            print("Customer name cannot be empty.")
        else:
            unit_price = ticket[1]
            total = unit_price * quantity

            cursor.execute("""
                INSERT INTO TicketSales
                    (customer_name, sale_date, total_amount)
                VALUES (?, date('now'), ?)
            """, (customer_name, total))

            sale_id = cursor.lastrowid

            cursor.execute("""
                INSERT INTO SaleItems
                    (sale_id, ticket_type_id, quantity, unit_price)
                VALUES (?, ?, ?, ?)
            """, (sale_id, ticket_type_id, quantity, unit_price))

            # Update available ticket inventory
            cursor.execute("""
                UPDATE TicketTypes
                SET qty_available = qty_available - ?
                WHERE ticket_type_id = ?
            """, (quantity, ticket_type_id))

            connection.commit()

            print("\nTicket sale successful!")
            print(f"Sale ID: {sale_id}")
            print(f"Customer: {customer_name}")
            print(f"Quantity: {quantity}")
            print(f"Total: ${total:.2f}")

    except ValueError:
        connection.rollback()
        print("Please enter valid numbers.")
    except sqlite3.Error as error:
        connection.rollback()
        print("Ticket sale failed:", error)

    connection.close()


# 7. View Financial Reports
def view_financial_reports():
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            Events.event_id,
            Events.event_name,
            Venues.rental_fee,
            COALESCE((
                SELECT SUM(SaleItems.quantity * SaleItems.unit_price)
                FROM TicketSales
                JOIN SaleItems
                    ON TicketSales.sale_id = SaleItems.sale_id
                JOIN TicketTypes
                    ON SaleItems.ticket_type_id = TicketTypes.ticket_type_id
                WHERE TicketTypes.event_id = Events.event_id
            ), 0) AS revenue,
            COALESCE((
                SELECT SUM(Performances.fee)
                FROM Performances
                WHERE Performances.event_id = Events.event_id
            ), 0) AS performer_cost
        FROM Events
        JOIN Venues ON Events.venue_id = Venues.venue_id
        ORDER BY Events.event_date
    """)

    reports = cursor.fetchall()

    print("\n========== FINANCIAL REPORTS ==========")

    total_revenue = 0
    total_expenses = 0

    for report in reports:
        event_id, name, rental_fee, revenue, performer_cost = report
        expenses = rental_fee + performer_cost
        profit = revenue - expenses

        total_revenue += revenue
        total_expenses += expenses

        print(f"""
Event: {name} (ID: {event_id})
Ticket Revenue: ${revenue:.2f}
Venue Rental: ${rental_fee:.2f}
Performer Fees: ${performer_cost:.2f}
Total Expenses: ${expenses:.2f}
Net Profit/Loss: ${profit:.2f}
----------------------------------------""")

    print("\n========== OVERALL TOTALS ==========")
    print(f"Total Revenue: ${total_revenue:.2f}")
    print(f"Total Expenses: ${total_expenses:.2f}")
    print(f"Overall Profit/Loss: ${total_revenue - total_expenses:.2f}")

    connection.close()

def delete_ticket_sale():
    connection = connect_db()
    cursor = connection.cursor()

    print("\n========== DELETE TICKET SALE ==========")

    cursor.execute("""
        SELECT sale_id, customer_name, sale_date, total_amount
        FROM TicketSales
        ORDER BY sale_id
    """)

    sales = cursor.fetchall()

    if not sales:
        print("No ticket sales found.")
        connection.close()
        return

    for sale in sales:
        print(f"Sale ID: {sale[0]} | Customer: {sale[1]} | "
              f"Date: {sale[2]} | Total: ${sale[3]:.2f}")

    try:
        sale_id = int(input("\nEnter Sale ID to delete: "))

        cursor.execute("""
            SELECT ticket_type_id, quantity
            FROM SaleItems
            WHERE sale_id = ?
        """, (sale_id,))

        items = cursor.fetchall()

        cursor.execute("""
            SELECT customer_name
            FROM TicketSales
            WHERE sale_id = ?
        """, (sale_id,))

        sale = cursor.fetchone()

        if sale is None:
            print("Sale ID not found.")
            connection.close()
            return

        confirm = input(
            f"Delete the sale for {sale[0]}? (yes/no): "
        ).lower()

        if confirm != "yes":
            print("Deletion cancelled.")
            connection.close()
            return

        # Restore ticket inventory
        for ticket_type_id, quantity in items:
            cursor.execute("""
                UPDATE TicketTypes
                SET qty_available = qty_available + ?
                WHERE ticket_type_id = ?
            """, (quantity, ticket_type_id))

        # Delete related sale items first
        cursor.execute("""
            DELETE FROM SaleItems
            WHERE sale_id = ?
        """, (sale_id,))

        # Delete the ticket sale
        cursor.execute("""
            DELETE FROM TicketSales
            WHERE sale_id = ?
        """, (sale_id,))

        connection.commit()
        print("Ticket sale deleted successfully!")
        print("Ticket inventory has been restored.")

    except ValueError:
        connection.rollback()
        print("Please enter a valid Sale ID.")

    except sqlite3.Error as error:
        connection.rollback()
        print("Database error:", error)

    finally:
        connection.close()


# Main Menu
def main():
    print("Connected successfully!")

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        ORDER BY name
    """)

    print("\nTables in database:")
    for table in cursor.fetchall():
        print(table[0])

    connection.close()

    while True:
        print("""
===================================
   MERCED THEATER MANAGEMENT
===================================

1. View Events
2. View Venues
3. View Performers
4. Check Venue Availability
5. Create an Event
6. Sell Tickets
7. View Financial Reports
8. Delete Ticket Sales
9. Exit

===================================
""")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            view_events()
        elif choice == "2":
            view_venues()
        elif choice == "3":
            view_performers()
        elif choice == "4":
            check_venue_availability()
        elif choice == "5":
            create_event()
        elif choice == "6":
            sell_tickets()
        elif choice == "7":
            view_financial_reports()
        elif choice == "8":
            delete_ticket_sale()
        elif choice == "9":
            print("Thank you for using Merced Theater Management!")
            break
        else:
            print("Invalid choice. Please enter a number from 1 to 9.")


if __name__ == "__main__":
    main()
