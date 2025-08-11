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

# Absolute directories based on this file location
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
    except Exception as e:
        print("Error creating CSV header:", e)
        print(traceback.format_exc())

# Ensure SQLite table exists
try:
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS uploads (
      filename TEXT,
      uploaded_at TEXT,
      content_type TEXT,
      size_bytes INTEGER
    )
    """)
    conn.commit()
    conn.close()
except Exception as e:
    print("Error preparing SQLite DB:", e)
    print(traceback.format_exc())

@app.post("/upload")
async def upload_file(file: UploadFile = File(...), request: Request = None):
    try:
        contents = await file.read()
        safe_name = file.filename  # optionally sanitize here
        save_path = os.path.join(UPLOADS_DIR, safe_name)

        # save file
        with open(save_path, "wb") as out:
            out.write(contents)

        # append CSV log
        try:
            with open(LOG_CSV, "a", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow([safe_name, datetime.utcnow().isoformat() + "Z", file.content_type, len(contents)])
        except Exception as e:
            print("Failed to append CSV log:", e)
            print(traceback.format_exc())

        # add SQLite row
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute("INSERT INTO uploads VALUES (?, ?, ?, ?)",
                        (safe_name, datetime.utcnow().isoformat() + "Z", file.content_type, len(contents)))
            conn.commit()
            conn.close()
        except Exception as e:
            print("Failed to insert into SQLite:", e)
            print(traceback.format_exc())

        return {"filename": safe_name, "path": save_path}
    except Exception as e:
        print("Unexpected error in upload endpoint:", e)
        print(traceback.format_exc())
        return {"error": "upload failed"}
