"""Seed the database with a demo account and sample data.

Run with:  ``python -m scripts.seed``  (or the ``cable-seed`` console script)

Idempotent: re-running it will not duplicate rows.
"""

from sqlalchemy import select

from app.database import SessionLocal, init_db
from app.models import Customer, MaintenanceRecord, Suggestion, User
from app.security import hash_password

DEMO_USER = ("admin", "Password123")

CUSTOMERS = [
    {
        "code": 1001,
        "name": "Asha Verma",
        "phone": "9876543210",
        "start_year": 2019,
        "address": "Patna",
    },
    {
        "code": 1002,
        "name": "Ravi Kumar",
        "phone": "9123456780",
        "start_year": 2020,
        "address": "Gaya",
    },
    {
        "code": 1003,
        "name": "Meena Singh",
        "phone": "9988776655",
        "start_year": 2020,
        "address": "Ranchi",
    },
    {
        "code": 1004,
        "name": "Imran Khan",
        "phone": "9090909090",
        "start_year": 2021,
        "address": "Patna",
    },
    {
        "code": 1005,
        "name": "Sunita Devi",
        "phone": "9001234567",
        "start_year": 2022,
        "address": "Muzaffarpur",
    },
    {
        "code": 1006,
        "name": "Arjun Mehta",
        "phone": "9811122233",
        "start_year": 2023,
        "address": "Bhagalpur",
    },
    {
        "code": 1007,
        "name": "Pooja Raj",
        "phone": "9700011122",
        "start_year": 2023,
        "address": "Patna",
    },
]

MAINTENANCE = [
    {"code": 2001, "name": "Premium HD Plan", "fees": 450, "rating": 8.6},
    {"code": 2002, "name": "Basic Plan", "fees": 200, "rating": 6.4},
    {"code": 2003, "name": "Sports Pack", "fees": 350, "rating": 9.1},
    {"code": 2004, "name": "Family Bundle", "fees": 520, "rating": 7.8},
    {"code": 2005, "name": "Set-top Repair", "fees": 150, "rating": 5.2},
    {"code": 2006, "name": "Cable Re-wiring", "fees": 300, "rating": 8.0},
]

SUGGESTIONS = [
    {
        "code": 3001,
        "name": "Ravi Kumar",
        "message": "Please add more regional channels to the basic plan.",
    },
    {"code": 3002, "name": "Asha Verma", "message": "The set-top box could use a faster guide."},
    {
        "code": 3003,
        "name": "Pooja Raj",
        "message": "Loved the quick maintenance visit — keep it up!",
    },
    {
        "code": 3004,
        "name": "Imran Khan",
        "message": "A mobile app for paying bills would be great.",
    },
]


def _seed_if_empty(db, model, rows):
    if db.scalar(select(model).limit(1)):
        return 0
    db.add_all([model(**row) for row in rows])
    return len(rows)


def main() -> None:
    init_db()
    with SessionLocal() as db:
        username, password = DEMO_USER
        if not db.scalar(select(User).where(User.username == username)):
            db.add(User(username=username, password_hash=hash_password(password)))
            print(f"Created demo user: {username} / {password}")

        added = (
            _seed_if_empty(db, Customer, CUSTOMERS)
            + _seed_if_empty(db, MaintenanceRecord, MAINTENANCE)
            + _seed_if_empty(db, Suggestion, SUGGESTIONS)
        )
        db.commit()
        print(f"Seed complete. Inserted {added} sample rows.")


if __name__ == "__main__":
    main()
