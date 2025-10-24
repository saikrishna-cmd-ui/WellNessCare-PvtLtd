import sqlite3

conn = sqlite3.connect("wellnesscare.db")
cur = conn.cursor()

cur.execute("SELECT * FROM hospital;")
rows = cur.fetchall()

if rows:
    print("✅ Hospitals in database:")
    for r in rows:
        print(r)
else:
    print("❌ No hospitals found!")

conn.close()
