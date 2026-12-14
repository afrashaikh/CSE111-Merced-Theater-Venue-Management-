
import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "theater.db")


# Connect to database (also adds any columns the program needs)
def connect_db():
    connection = sqlite3.connect(DB_PATH)
    connection.execute("PRAGMA foreign_keys = ON")
    cursor = connection.cursor()

    # Payment columns on TicketSales
    cursor.execute("PRAGMA table_info(TicketSales)")
    columns = [c[1] for c in cursor.fetchall()]

    payment_columns = {
        "cardholder_name": "TEXT",
        "card_last4": "TEXT",
        "card_exp_month": "INTEGER",
        "card_exp_year": "INTEGER",
        "payment_status": "TEXT",
    }
    for name, col_type in payment_columns.items():
        if name not in columns:
            cursor.execute(
                f"ALTER TABLE TicketSales ADD COLUMN {name} {col_type}"
            )

    # Owner + rebook columns on Events
    cursor.execute("PRAGMA table_info(Events)")
    event_columns = [c[1] for c in cursor.fetchall()]

    if "booked_by" not in event_columns:
        cursor.execute("ALTER TABLE Events ADD COLUMN booked_by TEXT")
    if "rebooked_from_event_id" not in event_columns:
        cursor.execute(
            "ALTER TABLE Events ADD COLUMN rebooked_from_event_id INTEGER"
        )

    # Approval columns (existing events are treated as already approved)
    if "venue_approval" not in event_columns:
        cursor.execute(
            "ALTER TABLE Events ADD COLUMN venue_approval TEXT DEFAULT 'PENDING'"
        )
        cursor.execute("UPDATE Events SET venue_approval = 'APPROVED'")
    if "manager_approval" not in event_columns:
        cursor.execute(
            "ALTER TABLE Events ADD COLUMN manager_approval TEXT DEFAULT 'PENDING'"
        )
        cursor.execute("UPDATE Events SET manager_approval = 'APPROVED'")

    # Backfill simulated payment details for older sales
    cursor.execute("""
        UPDATE TicketSales
        SET cardholder_name = customer_name,
            card_last4 = printf('%04d', 1000 + sale_id),
            card_exp_month = 12,
            card_exp_year = 2029,
            payment_status = 'SIMULATED'
        WHERE cardholder_name IS NULL
    """)

    connection.commit()
    return connection


# 1. View Events
def view_events():
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT Events.event_id, Events.event_name, Events.event_date,
               Venues.venue_name, EventManagers.name, Events.booked_by,
               Events.venue_approval, Events.manager_approval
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
Booked By: {event[5] or 'Not recorded'}
Venue Owner Approval: {event[6]}
Manager Approval: {event[7]}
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

    if not event_name:
        print("Event name cannot be empty.")
        connection.close()
        return

    cursor.execute("""
        SELECT event_id FROM Events
        WHERE event_name = ? COLLATE NOCASE
    """, (event_name,))
    if cursor.fetchone():
        print("An event with this name already exists. Please choose another name.")
        connection.close()
        return

    booked_by = input("Enter your full name (event owner): ").strip()
    if not booked_by:
        print("Owner name cannot be empty.")
        connection.close()
        return
    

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
                    (event_name, event_date, venue_id, manager_id, booked_by)
                VALUES (?, ?, ?, ?, ?)
            """, (event_name, event_date, venue_id, manager_id, booked_by))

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
            print("Status: PENDING approval by the venue owner and event manager.")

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
            WHERE venue_approval = 'APPROVED'
              AND manager_approval = 'APPROVED'
            ORDER BY event_date
        """)

        events = cursor.fetchall()

        if not events:
            print("No approved events are available for ticket sales.")
            connection.close()
            return

        print("\nAvailable events:")
        for event in events:
            print(f"{event[0]}. {event[1]}")

        event_id = int(input("Choose event ID: "))
        if event_id not in [event[0] for event in events]:
            print("Please choose an approved event from the list.")
            connection.close()
            return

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

            print(f"\nTotal Amount: ${total:.2f}")
            print("\n========== PAYMENT INFORMATION ==========")

            cardholder_name = input("Enter cardholder name: ").strip()
            if not cardholder_name:
                print("Cardholder name cannot be empty.")
                connection.close()
                return

            card_last4 = input("Enter last 4 digits of card: ").strip()
            if len(card_last4) != 4 or not card_last4.isdigit():
                print("Please enter exactly 4 digits.")
                connection.close()
                return

            expiration = input("Enter expiration date (MM/YYYY): ").strip()
            try:
                month_text, year_text = expiration.split("/")
                exp_month, exp_year = int(month_text), int(year_text)
                if not (1 <= exp_month <= 12) or len(year_text) != 4:
                    print("Invalid expiration date.")
                    connection.close()
                    return
            except ValueError:
                print("Please enter expiration in MM/YYYY format.")
                connection.close()
                return

            cursor.execute("""
                INSERT INTO TicketSales
                    (customer_name, sale_date, total_amount,
                     cardholder_name, card_last4, card_exp_month,
                     card_exp_year, payment_status)
                VALUES (?, datetime('now'), ?, ?, ?, ?, ?, 'SIMULATED')
            """, (customer_name, total, cardholder_name, card_last4,
                  exp_month, exp_year))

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
            print(f"Card ending in: {card_last4}")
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


# 9. Delete an Event
def delete_event():
    connection = connect_db()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT event_id, event_name, event_date, booked_by
            FROM Events
            ORDER BY event_date
        """)

        events = cursor.fetchall()

        print("\n========== DELETE EVENT ==========")

        if not events:
            print("No events available to delete.")
            return

        for event in events:
            print(
                f"Event ID: {event[0]} | Name: {event[1]} | "
                f"Date: {event[2]} | Owner: {event[3] or 'Not recorded'}"
            )

        event_id = input("\nEnter Event ID to delete: ").strip()

        if not event_id.isdigit():
            print("Invalid Event ID.")
            return

        event_id = int(event_id)

        cursor.execute("""
            SELECT event_name, booked_by
            FROM Events
            WHERE event_id = ?
        """, (event_id,))

        event = cursor.fetchone()

        if not event:
            print("Event not found.")
            return

        event_name, booked_by = event

        if not booked_by:
            print(
                "This event has no recorded owner, so it cannot be "
                "deleted through owner verification."
            )
            return

        owner_name = input(
            "Enter the owner's full name to verify deletion: "
        ).strip()

        if owner_name.casefold() != booked_by.casefold():
            print("Owner verification failed. Event was not deleted.")
            return

        # Block deletion if tickets have been sold
        cursor.execute("""
            SELECT COUNT(*)
            FROM SaleItems
            JOIN TicketTypes
                ON SaleItems.ticket_type_id = TicketTypes.ticket_type_id
            WHERE TicketTypes.event_id = ?
        """, (event_id,))

        if cursor.fetchone()[0] > 0:
            print(
                "Cannot delete this event because tickets "
                "have already been sold."
            )
            return

        # Block deletion if another event was rebooked from this one
        cursor.execute("""
            SELECT COUNT(*)
            FROM Events
            WHERE rebooked_from_event_id = ?
        """, (event_id,))

        if cursor.fetchone()[0] > 0:
            print(
                "Cannot delete this event because another event "
                "is rebooked from it."
            )
            return

        confirm = input(
            f"Are you sure you want to delete '{event_name}'? (yes/no): "
        ).strip().lower()

        if confirm != "yes":
            print("Deletion cancelled.")
            return

        cursor.execute("DELETE FROM Performances WHERE event_id = ?", (event_id,))
        cursor.execute("DELETE FROM TicketTypes WHERE event_id = ?", (event_id,))
        cursor.execute("DELETE FROM Events WHERE event_id = ?", (event_id,))

        connection.commit()
        print(f"Event '{event_name}' successfully deleted!")

    except sqlite3.Error as error:
        connection.rollback()
        print("Database error:", error)

    finally:
        connection.close()


# 10. Rebook an Event
def rebook_event():
    connection = connect_db()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT Events.event_id, Events.event_name, Events.event_date,
                   COALESCE((
                       SELECT SUM(SaleItems.quantity * SaleItems.unit_price)
                       FROM SaleItems
                       JOIN TicketTypes
                           ON SaleItems.ticket_type_id = TicketTypes.ticket_type_id
                       WHERE TicketTypes.event_id = Events.event_id
                   ), 0)
                   - Venues.rental_fee
                   - COALESCE((
                       SELECT SUM(Performances.fee)
                       FROM Performances
                       WHERE Performances.event_id = Events.event_id
                   ), 0) AS profit
            FROM Events
            JOIN Venues ON Events.venue_id = Venues.venue_id
            ORDER BY profit DESC
        """)

        events = cursor.fetchall()

        print("\n========== REBOOK EVENT (most profitable first) ==========")

        if not events:
            print("No events found.")
            return

        for event in events:
            print(
                f"ID: {event[0]} | {event[1]} | {event[2]} | "
                f"Net: ${event[3]:.2f}"
            )

        old_id = input("\nEnter Event ID to rebook: ").strip()

        if not old_id.isdigit():
            print("Invalid Event ID.")
            return

        old_id = int(old_id)

        cursor.execute("""
            SELECT event_name, venue_id, manager_id, booked_by
            FROM Events
            WHERE event_id = ?
        """, (old_id,))

        old = cursor.fetchone()

        if not old:
            print("Event not found.")
            return

        new_date = input("Enter new event date (YYYY-MM-DD): ").strip()

        cursor.execute("""
            SELECT 1
            FROM Events
            WHERE venue_id = ?
            AND date(event_date) = date(?)
        """, (old[1], new_date))

        if cursor.fetchone():
            print("That venue is already booked on that date.")
            return

        new_name = f"{old[0]} (Rebooked {new_date})"

        cursor.execute("""
            INSERT INTO Events
                (event_name, event_date, venue_id, manager_id,
                 booked_by, rebooked_from_event_id)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (new_name, new_date, old[1], old[2], old[3], old_id))

        new_id = cursor.lastrowid

        # Copy ticket types with fresh inventory (original stock restored)
        cursor.execute("""
            SELECT ticket_type_id, category, price, qty_available
            FROM TicketTypes
            WHERE event_id = ?
        """, (old_id,))

        for tt_id, category, price, qty in cursor.fetchall():
            cursor.execute("""
                SELECT COALESCE(SUM(quantity), 0)
                FROM SaleItems
                WHERE ticket_type_id = ?
            """, (tt_id,))
            sold = cursor.fetchone()[0]

            cursor.execute("""
                INSERT INTO TicketTypes
                    (event_id, category, price, qty_available)
                VALUES (?, ?, ?, ?)
            """, (new_id, category, price, qty + sold))

        connection.commit()
        print(f"Event rebooked! New Event ID: {new_id} ({new_name})")

    except sqlite3.Error as error:
        connection.rollback()
        print("Database error:", error)

    finally:
        connection.close()


# 11. Adjust Ticket Price
def adjust_ticket_price():
    connection = connect_db()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT TicketTypes.ticket_type_id, Events.event_name,
                   TicketTypes.category, TicketTypes.price
            FROM TicketTypes
            JOIN Events ON TicketTypes.event_id = Events.event_id
            ORDER BY Events.event_date, TicketTypes.ticket_type_id
        """)

        rows = cursor.fetchall()

        print("\n========== ADJUST TICKET PRICE ==========")

        if not rows:
            print("No ticket types found.")
            return

        for row in rows:
            print(f"Ticket ID: {row[0]} | {row[1]} | {row[2]} | ${row[3]:.2f}")

        ticket_id = input("\nEnter Ticket Type ID: ").strip()

        if not ticket_id.isdigit():
            print("Invalid Ticket Type ID.")
            return

        try:
            new_price = float(input("Enter new price: ").strip())
        except ValueError:
            print("Please enter a valid price.")
            return

        if new_price < 0:
            print("Price cannot be negative.")
            return

        cursor.execute("""
            UPDATE TicketTypes
            SET price = ?
            WHERE ticket_type_id = ?
        """, (new_price, int(ticket_id)))

        if cursor.rowcount == 0:
            print("Ticket type not found.")
            return

        connection.commit()
        print("Ticket price updated! (Past sales keep their original price.)")

    except sqlite3.Error as error:
        connection.rollback()
        print("Database error:", error)

    finally:
        connection.close()


# 12. Book a Performer for an Event
def add_performance():
    connection = connect_db()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT event_id, event_name, event_date
            FROM Events
            ORDER BY event_date
        """)
        events = cursor.fetchall()

        print("\n========== BOOK A PERFORMER ==========")

        if not events:
            print("No events found.")
            return

        for event in events:
            print(f"Event ID: {event[0]} | {event[1]} | {event[2]}")

        event_id = input("\nEnter Event ID: ").strip()

        cursor.execute("""
            SELECT performer_id, stage_name, genre
            FROM Performers
            ORDER BY stage_name
        """)
        performers = cursor.fetchall()

        print()
        for performer in performers:
            print(
                f"Performer ID: {performer[0]} | "
                f"{performer[1]} | {performer[2]}"
            )

        performer_id = input("\nEnter Performer ID: ").strip()

        if not (event_id.isdigit() and performer_id.isdigit()):
            print("IDs must be numbers.")
            return

        fee = float(input("Enter performer fee: ").strip())

        if fee < 0:
            print("Fee cannot be negative.")
            return

        # Only use set_order if the Performances table has that column
        cursor.execute("PRAGMA table_info(Performances)")
        perf_columns = [c[1] for c in cursor.fetchall()]

        if "set_order" in perf_columns:
            set_order = int(input("Enter set order (1 = first): ").strip())
            if set_order < 1:
                print("Set order must be 1 or higher.")
                return
            cursor.execute("""
                INSERT INTO Performances
                    (event_id, performer_id, fee, set_order)
                VALUES (?, ?, ?, ?)
            """, (int(event_id), int(performer_id), fee, set_order))
        else:
            cursor.execute("""
                INSERT INTO Performances (event_id, performer_id, fee)
                VALUES (?, ?, ?)
            """, (int(event_id), int(performer_id), fee))

        connection.commit()
        print("Performer booked for the event!")

    except ValueError:
        connection.rollback()
        print("Please enter valid numbers.")

    except sqlite3.Error as error:
        connection.rollback()
        print("Database error:", error)

    finally:
        connection.close()


# 13. Approve or Reject a Booking
def approve_booking():
    connection = connect_db()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT Events.event_id, Events.event_name, Events.event_date,
                   Venues.venue_name, VenueOwners.owner_name,
                   EventManagers.name,
                   Events.venue_approval, Events.manager_approval
            FROM Events
            JOIN Venues ON Events.venue_id = Venues.venue_id
            JOIN VenueOwners ON Venues.owner_id = VenueOwners.owner_id
            JOIN EventManagers ON Events.manager_id = EventManagers.manager_id
            WHERE Events.venue_approval != 'REJECTED'
              AND Events.manager_approval != 'REJECTED'
              AND (Events.venue_approval = 'PENDING'
                   OR Events.manager_approval = 'PENDING')
            ORDER BY Events.event_date
        """)

        pending = cursor.fetchall()

        print("\n========== BOOKING APPROVALS ==========")

        if not pending:
            print("No bookings are waiting for approval.")
            return

        for event in pending:
            print(f"""
Event ID: {event[0]} | {event[1]} | {event[2]}
Venue: {event[3]} (Owner: {event[4]})
Manager: {event[5]}
Venue Owner Approval: {event[6]}
Manager Approval: {event[7]}""")

        event_id = input("\nEnter Event ID: ").strip()
        if not event_id.isdigit():
            print("Invalid Event ID.")
            return

        matching_events = [event for event in pending if event[0] == int(event_id)]
        if not matching_events:
            print("That event is not waiting for approval.")
            return

        event = matching_events[0]

        print("\nApprove as:")
        print("1. Venue Owner")
        print("2. Event Manager")
        role = input("Choose 1 or 2: ").strip()

        if role == "1":
            expected_name, column = event[4], "venue_approval"
            if event[6] != "PENDING":
                print("The venue owner has already responded.")
                return
        elif role == "2":
            expected_name, column = event[5], "manager_approval"
            if event[7] != "PENDING":
                print("The event manager has already responded.")
                return
            if event[6] != "APPROVED":
                print("The venue owner must approve this booking first.")
                return
        else:
            print("Invalid choice.")
            return

        name = input("Enter your full name to verify: ").strip()
        if name.casefold() != expected_name.casefold():
            print("Name does not match the assigned approver. No change made.")
            return

        decision = input("Approve or reject? (approve/reject): ").strip().lower()
        if decision == "approve":
            status = "APPROVED"
        elif decision == "reject":
            status = "REJECTED"
        else:
            print("Please type approve or reject.")
            return

        cursor.execute(
            f"UPDATE Events SET {column} = ? WHERE event_id = ?",
            (status, event[0])
        )
        connection.commit()
        print(f"Booking {status.lower()}.")

    except sqlite3.Error as error:
        connection.rollback()
        print("Database error:", error)

    finally:
        connection.close()


# 14. Manage Ticket Types
def manage_ticket_types():
    connection = connect_db()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT event_id, event_name, event_date
            FROM Events
            WHERE venue_approval = 'APPROVED'
              AND manager_approval = 'APPROVED'
            ORDER BY event_date
        """)

        events = cursor.fetchall()
        print("\n========== MANAGE TICKET TYPES ==========")

        if not events:
            print("No fully approved events available.")
            return

        for event in events:
            print(f"Event ID: {event[0]} | {event[1]} | {event[2]}")

        event_id = input("\nEnter Event ID: ").strip()
        approved_event_ids = [event[0] for event in events]
        if not event_id.isdigit() or int(event_id) not in approved_event_ids:
            print("Please choose an approved event from the list.")
            return

        event_id = int(event_id)
        cursor.execute("""
            SELECT ticket_type_id, category, price, qty_available
            FROM TicketTypes
            WHERE event_id = ?
            ORDER BY ticket_type_id
        """, (event_id,))

        print("\nCurrent ticket types:")
        for ticket in cursor.fetchall():
            print(
                f"Ticket ID: {ticket[0]} | {ticket[1]} | "
                f"${ticket[2]:.2f} | Available: {ticket[3]}"
            )

        print("\n1. Add a new ticket type")
        print("2. Change quantity available")
        print("3. Remove a ticket type")
        action = input("Choose an option: ").strip()

        if action == "1":
            category = input("Enter ticket category (e.g. Student): ").strip()
            if not category:
                print("Category cannot be empty.")
                return

            cursor.execute("""
                SELECT 1 FROM TicketTypes
                WHERE event_id = ? AND category = ? COLLATE NOCASE
            """, (event_id, category))
            if cursor.fetchone():
                print("This event already has that ticket category.")
                return

            try:
                price = float(input("Enter price: ").strip())
                quantity = int(input("Enter quantity available: ").strip())
            except ValueError:
                print("Please enter valid numbers.")
                return

            if price < 0 or quantity < 0:
                print("Price and quantity cannot be negative.")
                return

            cursor.execute("""
                INSERT INTO TicketTypes
                    (event_id, category, price, qty_available)
                VALUES (?, ?, ?, ?)
            """, (event_id, category, price, quantity))
            connection.commit()
            print(f"Ticket type '{category}' added.")

        elif action in ("2", "3"):
            ticket_id = input("Enter Ticket ID: ").strip()
            if not ticket_id.isdigit():
                print("Invalid Ticket ID.")
                return

            cursor.execute("""
                SELECT category FROM TicketTypes
                WHERE ticket_type_id = ? AND event_id = ?
            """, (int(ticket_id), event_id))
            ticket = cursor.fetchone()
            if not ticket:
                print("That ticket does not belong to this event.")
                return

            if action == "2":
                try:
                    quantity = int(input("Enter new quantity available: ").strip())
                except ValueError:
                    print("Please enter a valid number.")
                    return

                if quantity < 0:
                    print("Quantity cannot be negative.")
                    return

                cursor.execute("""
                    UPDATE TicketTypes SET qty_available = ?
                    WHERE ticket_type_id = ?
                """, (quantity, int(ticket_id)))
                connection.commit()
                print(f"Quantity for '{ticket[0]}' updated.")
            else:
                cursor.execute("""
                    SELECT COUNT(*) FROM SaleItems
                    WHERE ticket_type_id = ?
                """, (int(ticket_id),))
                if cursor.fetchone()[0] > 0:
                    print("Cannot remove a ticket type that has sales.")
                    return

                confirmation = input(
                    f"Remove '{ticket[0]}'? (yes/no): "
                ).strip().lower()
                if confirmation != "yes":
                    print("Removal cancelled.")
                    return

                cursor.execute(
                    "DELETE FROM TicketTypes WHERE ticket_type_id = ?",
                    (int(ticket_id),)
                )
                connection.commit()
                print("Ticket type removed.")
        else:
            print("Invalid option.")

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
9. Delete an Event
10. Rebook an Event
11. Adjust Ticket Price
12. Book a Performer for an Event
13. Approve or Reject a Booking
14. Manage Ticket Types
15. Exit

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
            delete_event()
        elif choice == "10":
            rebook_event()
        elif choice == "11":
            adjust_ticket_price()
        elif choice == "12":
            add_performance()
        elif choice == "13":
            approve_booking()
        elif choice == "14":
            manage_ticket_types()
        elif choice == "15":
            print("Thank you for using Merced Theater Management!")
            break
        else:
            print("Invalid choice. Please enter a number from 1 to 15.")


if __name__ == "__main__":
    main()
