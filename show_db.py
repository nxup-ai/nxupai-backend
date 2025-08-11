import sqlite3
db = r"C:\Users\Achre\backend\uploads\audit.db"
conn = sqlite3.connect(db)
for row in conn.execute("SELECT * FROM uploads ORDER BY uploaded_at DESC LIMIT 20"):
    print(row)
conn.close()
