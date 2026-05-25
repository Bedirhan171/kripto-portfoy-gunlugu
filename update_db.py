import sqlite3
import os

db_path = os.path.join('instance', 'crypto_tracker.db')
if not os.path.exists(db_path):
    print(f"Error: {db_path} not found")
    exit(1)

conn = sqlite3.connect(db_path)
try:
    conn.execute('ALTER TABLE users ADD COLUMN starting_balance FLOAT DEFAULT 0.0')
    print("Added starting_balance")
except Exception as e:
    print(e)

try:
    conn.execute('ALTER TABLE users ADD COLUMN telegram_chat_id VARCHAR(50)')
    print("Added telegram_chat_id")
except Exception as e:
    print(e)

conn.commit()
conn.close()
print("Done")
