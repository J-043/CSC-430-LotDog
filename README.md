# CSC-430 LotDog
Final project for CSC-430 Database Management Systems. A parking lot management system supporting many users, multiple user roles, log-in authentication, and real time alerts. Fullstack application with a Python front-end and a MySQL back-end, which leveraged the MySQL-Connector API.

---

## Features

- **Role-based access** — separate interfaces for Drivers, Parking Attendants, Traffic Control Officers, and System Admins
- **Parking space management** — real-time status tracking (Vacant, Occupied, Reserved)
- **Reservations & payments** — drivers can reserve spots and pay via card, cash, or check
- **Traffic incident logging** — incidents are recorded with location, timestamp, and involved parties
- **Automated reporting** — database triggers auto-generate reports on user logins and payments
- **System alerts** — administrators and TCOs can broadcast lot status alerts

---

## Tech Stack

| Layer     | Technology                    |
|-----------|-------------------------------|
| Frontend  | Python, Pygame                |
| Database  | MySQL                         |
| Connector | `mysql-connector-python`      |

---

## Database Schema

The `lotDog` database contains the following tables:

- **users** — user accounts with roles (`DRIVER`, `PARKING ASSISTANT`, `TRAFFIC OFFICER`, `SYSTEM ADMIN`)
- **vehicle** — vehicles linked to owner accounts
- **parking_space** — individual spaces with status tracking
- **reservation** — links drivers to spaces with start/end times
- **payment** — payment records tied to reservations
- **traffic_incident** — incident logs with involved user references
- **report** — admin-generated reports (also auto-created via triggers)
- **alert** — system-wide alert messages
- **user_login** — login timestamps for all users

### Triggers

- `trg_report_after_login` — logs a report entry whenever a user logs in
- `trg_report_after_payment` — logs a report entry whenever a payment is recorded

---

## Setup

### Prerequisites

- Python 3.x
- MySQL Server
- `pygame` and `mysql-connector-python` packages

```bash
pip install pygame mysql-connector-python
```

### Database

1. Run `lotDogDatabase.sql` in your MySQL client to create and initialize the database:

```bash
mysql -u root -p < lotDogDatabase.sql
```

2. Update the connection credentials in `lotdog.py`:

```python
conn = mysql.connector.connect(
    host="localhost",
    user="your_username",
    password="your_password",
    database="lotdog"
)
```

### Run

```bash
python lotdog.py
```

---

## User Roles & Screens

| Role              | Capabilities                                                  |
|-------------------|---------------------------------------------------------------|
| Driver            | View lot, reserve spots, view profile, manage payments        |
| Parking Attendant | View all spaces, toggle space status, open/close gate         |
| Traffic Officer   | Monitor occupancy, issue alerts, open/close gate              |
| System Admin      | Full access including reports                                 |

---

## Known Limitations

- In-memory space state (the `SPACES` array) is not fully synced to the database on every action
- Single-user session only; no concurrent access handling
- Louisiana license plate format assumed (6-character max)
