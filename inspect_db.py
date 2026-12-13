import sqlite3
import os

dataset_dir = "dataset"
# Find all .db or .sqlite files
db_files = [f for f in os.listdir(dataset_dir) if f.endswith('.db') or f.endswith('.sqlite')]

for db_file in db_files:
    db_path = os.path.join(dataset_dir, db_file)
    print(f"\n--- Inspecting {db_file} ---")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Get list of tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()
    
    for table in tables:
        table_name = table[0]
        print(f"\nTable: {table_name}")
        cursor.execute(f"PRAGMA table_info({table_name});")
        columns = cursor.fetchall()
        for col in columns:
            print(f"  - {col[1]} ({col[2]})")
            
    conn.close()