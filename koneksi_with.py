import sqlite3


with sqlite3.connect('film.db') as conn:
    cursor = conn.cursor()
    
    # Buat tabel
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS film (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            judul TEXT NOT NULL UNIQUE,
            durasi TEXT NOT NULL,
            kategori TEXT NOT NULL
        )
    ''')
    
    

print("Selesai!")