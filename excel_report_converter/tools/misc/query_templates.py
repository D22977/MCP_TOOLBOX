import sqlite3
import os

db_path = os.path.join(os.path.dirname(__file__), '..', '..', 'excel_reports.db')
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print('Querying available templates...')
cursor.execute("SELECT DISTINCT report_type, template_name FROM template_definitions;")
rows = cursor.fetchall()

if rows:
    for row in rows:
        print(row)
else:
    print('No template definitions found.')

conn.close()
