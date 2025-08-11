Set-Location "C:\Users\Achre\backend"

# backup current main.py first (already done earlier) but do again just in case
if (Test-Path .\main.py) { Copy-Item .\main.py .\main.py.bak -Force }

@'
from fastapi import FastAPI, File, UploadFile, Request
from fastapi.middleware.cors import CORSMiddleware
import os
from datetime import datetime
import csv
import sqlite3
import traceback

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOADS_DIR = os.path.join(BASE_DIR, "uploads")
os.makedirs(UPLOADS_DIR, exist_ok=True)

LOG_CSV = os.path.join(UPLOADS_DIR, "log.csv")
DB_PATH = os.path.join(UPLOADS_DIR, "audit.db")

# Ensure CSV header exists
if not os.path.exists(LOG_CSV):
    try:
        with open(LOG_CSV, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["filename", "uploaded_at_utc", "content_type", "size_bytes"])
        print("Created CSV header at", LOG_CSV)
    except Exception as e:
        print("Error creating CSV header:", e)
        print(traceback.format_exc())

# Ensure SQLite table exists
try:
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(\"\"\"
    CREATE TABLE IF NOT EXISTS uploads (
      filename TEXT,
      uploaded_at TEXT,
      content_type TEXT,
      size_bytes INTEGER
    )
    \"\"\")
    conn.commit()
    conn.close()
    print("SQLite DB ready at", DB_PATH)
except Exception as e:
    print("Error preparing SQLite DB:", e)
    print(traceback.format_exc())

@app.post("/upload")
async def upload_file(file: UploadFile = File(...), request: Request = None):
    print("=== upload called ===")
    csv_ok = False
    db_ok = False
    try:
        contents = await file.read()
        safe_name = file.filename
        save_path = os.path.join(UPLOADS_DIR, safe_name)
        print("Saving file to:", save_path)

        with open(save_path, "wb") as out:
            out.write(contents)
        print("File saved, bytes:", len(contents))

        # append CSV log
        try:
            print("Attempting CSV append to:", LOG_CSV)
            with open(LOG_CSV, "a", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow([safe_name, datetime.utcnow().isoformat() + "Z", file.content_type, len(contents)])
            csv_ok = True
            print("CSV append succeeded")
        except Exception as e:
            print("Failed to append CSV log:", e)
            print(traceback.format_exc())

        # add SQLite row
        try:
            print("Attempting DB insert into:", DB_PATH)
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute("INSERT INTO uploads VALUES (?, ?, ?, ?)",
                        (safe_name, datetime.utcnow().isoformat() + "Z", file.content_type, len(contents)))
            conn.commit()
            conn.close()
            db_ok = True
            print("DB insert succeeded")
        except Exception as e:
            print("Failed to insert into SQLite:", e)
            print(traceback.format_exc())

        return {
            "filename": safe_name,
            "saved_path": save_path,
            "csv_appended": csv_ok,
            "db_inserted": db_ok
        }
    except Exception as e:
        print("Unexpected error in upload endpoint:", e)
        print(traceback.format_exc())
        return {"error": "upload failed"}
'@ | Out-File -FilePath .\main.py -Encoding utf8 -Force

Write-Host "Wrote debug main.py (backup at main.py.bak)."
