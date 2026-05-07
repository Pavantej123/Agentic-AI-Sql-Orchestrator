import sqlite3
import pandas as pd
from faker import Faker
import random
import os

DB_PATH = "data/nexuscorp.db"

fake = Faker()

if os.path.exists(DB_PATH):
    os.remove(DB_PATH)

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE employees (
    id INTEGER PRIMARY KEY,
    name TEXT,
    dept TEXT,
    leave_balance INTEGER,
    salary INTEGER
)
""")

for i in range(1, 101):
    cursor.execute(
        "INSERT INTO employees VALUES (?, ?, ?, ?, ?)",
        (
            i,
            fake.name(),
            random.choice(['IT', 'HR', 'Sales', 'Finance']),
            random.randint(5, 30),
            random.randint(50000, 150000)
        )
    )

conn.commit()
conn.close()

print("Synthetic Enterprise Database Created!")