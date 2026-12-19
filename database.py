import sqlite3
from datetime import datetime

def init_db():
   conn = sqlite3.connect("flights.db")
   cur = conn.cursor()
   cur.execute("""CREATE TABLE IF NOT EXISTS flights (
        id INTEGER PRIMARY KEY,
        created TEXT,
        departure TEXT,
        arrival TEXT,
        cruise_speed REAL,
        distance REAL,
        flight_time REAL,
        fuel_burn REAL,
        fuel REAL
    )""")
   conn.commit()
   conn.close()

def save_flight(departure, arrival, cruise_speed, fuel_burn, distance, flight_time, fuel):
    time = datetime.now().strftime("%Y-%m-%d %H:%M")
    conn = sqlite3.connect("flights.db")
    cur = conn.cursor()
    cur.execute("""
            INSERT INTO flights(created, departure, arrival, cruise_speed, fuel_burn, distance, flight_time, fuel) VALUES (?,?,?,?,?,?,?,?)""",
            (time, departure, arrival, cruise_speed, fuel_burn, distance, flight_time, fuel)
            )
    conn.commit()
    conn.close()

def get_flight():
    conn = sqlite3.connect("flights.db")
    cur = conn.cursor()
    cur.execute("""
            SELECT created, departure, arrival, cruise_speed, fuel_burn, distance, flight_time, fuel FROM flights ORDER BY id DESC
            """)
    rows = cur.fetchall()
    conn.close()
    return rows


if __name__ == "__main__":
    init_db()
    save_flight("CYUL", "CYQB", 120, 40, 125.9, 1.05, 47)


