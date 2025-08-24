
import sqlite3
import os

db_path = r'C:\dev\excel_reports.db'
print(f"Checking database at: {db_path}")
if not os.path.exists(db_path):
    print("Database file does not exist.")
else:
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        print("Connection successful.")
        
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        
        if tables:
            print("Tables found:")
            for table in tables:
                print(f"- {table[0]}")
        else:
            print("No tables found in the database.")
            
        conn.close()
    except Exception as e:
        print(f"An error occurred: {e}")
