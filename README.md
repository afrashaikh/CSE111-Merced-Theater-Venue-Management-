# Merced Theater Venue Management

**CSE 111, Fall 2026 · Project Checkpoints 2 and 3**
**Team:** Abaigael Savio, Afra Shaikh

A SQLite3 database for booking events, managing venues and performers, and selling tickets at Merced Theater. It has 9 tables: VenueOwners, Venues, EventManagers, Performers, Events, Performances, TicketTypes, TicketSales, and SaleItems.

Checkpoint 3 adds a command-line application (`main.py`) on top of the database. It uses Python 3 and the built-in `sqlite3` module, so nothing needs to be installed.

## Files

| File | Purpose |
|---|---|
| `Checkpoint2-dbase.sqlite3` | The Checkpoint 2 database: all 9 tables, populated with sample data. |
| `Checkpoint2-script.sql` | The graded Checkpoint 2 script: 44 numbered statements (simple, intermediate, and complex), each with a short explanation. |
| `Checkpoint2.sql` | Supporting file. Rebuilds the whole Checkpoint 2 database from an empty file. Not for grading. |
| `main.py` | The Checkpoint 3 application: a numbered command-line menu with 15 options. |
| `setup_database.py` | Creates the 9 tables for the application. Run it once to build `theater.db`. |
| `sample_data.sql` | Loads the sample data into `theater.db`. |
| `theater.db` | The application's database. Created by the two files above. |

## How to run the application (Checkpoint 3)

Put `main.py`, `setup_database.py` and `sample_data.sql` in the same folder, then run:

```
python setup_database.py
sqlite3 theater.db ".read sample_data.sql"
python main.py
```

If `python` is not recognized on Windows, use `py` instead. `main.py` must stay in the same folder as `theater.db`, because it looks for the database next to itself.

To start over with fresh sample data, delete `theater.db` and run the first two commands again.

### Menu options

| # | Option | What it does |
|---|---|---|
| 1 | View Events | Lists events with venue, manager, owner and approval status. |
| 2 | View Venues | Lists venues with capacity, rental fee and owner. |
| 3 | View Performers | Lists performers with genre and contact email. |
| 4 | Check Venue Availability | Shows which venues are free on a given date. |
| 5 | Create an Event | Creates an event (starts as pending approval) with default General Admission and VIP tickets. Blocks duplicate names and double-booked venues. |
| 6 | Sell Tickets | Sells tickets for an approved event with simulated payment, and updates the ticket stock. |
| 7 | View Financial Reports | Shows revenue, venue rental, performer fees and net profit for each event, plus overall totals. |
| 8 | Delete Ticket Sales | Deletes a sale and puts the tickets back in stock. |
| 9 | Delete an Event | Deletes an event after the owner's name is verified. Blocked if tickets were sold or another event was rebooked from it. |
| 10 | Rebook an Event | Copies an event, with fresh ticket stock, to a new date. The new event goes through approval again. |
| 11 | Adjust Ticket Price | Changes the price of a ticket type. Past sales keep their original price. |
| 12 | Book a Performer for an Event | Adds a performer to an event with a fee and set order. |
| 13 | Approve or Reject a Booking | The venue owner approves first, then the event manager. Either can reject. |
| 14 | Manage Ticket Types | Adds a ticket type, changes the quantity available, or removes a type that has no sales. |
| 15 | Exit | Closes the program. |

### Booking workflow

1. An event is created with option 5 and starts as **PENDING**.
2. The venue owner approves it with option 13.
3. The event manager approves it with option 13.
4. Once both have approved, ticket types can be managed (option 14) and tickets can be sold (option 6).

Approval is checked by name. The venue owner must type the owner name stored for that venue (for example `Merced Community Arts` for Merced Theater), and the manager must type the manager name assigned to the event (for example `Jordan Lee`). This is a simple name check, not a login system.

### Notes on the application

- **Input is validated.** The program lists the available IDs first, then checks that IDs are numbers, quantities are above zero, names are not empty, and card details are in the right format.
- **All SQL uses `?` placeholders.** User input is never added to a query as text.
- **Writes are committed together.** If an error happens, the change is rolled back.
- **Payment is simulated.** Only the cardholder name, the last 4 digits and the expiration date are stored, and the payment status is `SIMULATED`. Full card numbers are never asked for or saved.
- **The sample events are already approved.** `sample_data.sql` marks the 12 sample events as approved, and sets each event's owner to its event manager. For example, "Jazz Under the Stars" is owned by `Jordan Lee`.
- **Deleting a sample event.** Most sample events have ticket sales, so the program will not delete them. Create a new event with option 5 to try option 9.

### Schema changes since Checkpoint 2

The application adds columns to two tables. `setup_database.py` creates them, so nothing needs to be done by hand.

| Table | New columns | Used for |
|---|---|---|
| Events | `booked_by`, `venue_approval`, `manager_approval` | Event owner and the two-step booking approval. |
| TicketSales | `cardholder_name`, `card_last4`, `card_exp_month`, `card_exp_year`, `payment_status` | Simulated payment details. |

The Checkpoint 2 script noted that "Submit Booking Request" and "Approve venue rental" were not modeled. The application now covers the approval step with the two approval columns on `Events`.

## How to run the Checkpoint 2 script (for grading)

Put `Checkpoint2-dbase.sqlite3` and `Checkpoint2-script.sql` in the same folder, then run:

```
sqlite3 Checkpoint2-dbase.sqlite3
.read Checkpoint2-script.sql
```

The script prints the results of every query. It should finish with no errors.

## Important notes

- **Run the script once on the database as submitted.** A few statements make permanent changes: Statement 04 adds an event manager, Statement 05 changes a venue fee, and Statements 15 and 20 raise some ticket prices and performer fees. Running the script a second time on the same file fails with a duplicate-key error in Statement 04.
- **To test more than once, use a copy:**
  ```
  cp Checkpoint2-dbase.sqlite3 test.sqlite3
  sqlite3 test.sqlite3
  .read Checkpoint2-script.sql
  ```
- **Demo data cleans itself up.** The trigger tests (Statements 31 and 32) and the use-case section (Statements 33 to 42) insert demo rows and delete them again before the script ends.
- **Do not run `Checkpoint2.sql` on the submitted database.** It creates the tables, so it only works on an empty file:
  ```
  sqlite3 new.sqlite3
  .read Checkpoint2.sql
  ```
- **Keep the two databases separate.** Do not run `Checkpoint2-script.sql` on `theater.db`. The script adds triggers that change ticket stock and sale totals automatically, and `main.py` already does that itself, so the numbers would be counted twice. Do not point `main.py` at a Checkpoint 2 database either.

## Schema changes since Checkpoint 1

None to the tables. The Checkpoint 2 script adds one view (`EventFinancials`) and three triggers (`trg_events_after_rebook`, `trg_saleitems_after_insert`, `trg_saleitems_after_delete`). More detail is in the header of `Checkpoint2-script.sql`. The Checkpoint 3 changes are listed above under "Schema changes since Checkpoint 2".
