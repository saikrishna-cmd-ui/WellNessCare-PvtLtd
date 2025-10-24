import sqlite3

# Connect to the database (creates one if it doesn't exist)
conn = sqlite3.connect("wellnesscare.db")
cur = conn.cursor()

# Create the hospital table
cur.execute("""
CREATE TABLE IF NOT EXISTS hospital (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    address TEXT NOT NULL
);
""")

# Create the doctor table
cur.execute("""
CREATE TABLE IF NOT EXISTS doctor (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    specialization TEXT NOT NULL,
    hospital_id INTEGER,
    FOREIGN KEY (hospital_id) REFERENCES hospital (id)
);
""")

# Create the patient table
cur.execute("""
CREATE TABLE IF NOT EXISTS patient (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    age INTEGER,
    disease TEXT,
    hospital_id INTEGER,
    doctor_id INTEGER,
    FOREIGN KEY (hospital_id) REFERENCES hospital (id),
    FOREIGN KEY (doctor_id) REFERENCES doctor (id)
);
""")

conn.commit()
conn.close()

print("✅ Database initialized successfully!")
