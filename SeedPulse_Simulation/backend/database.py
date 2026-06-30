import sqlite3
import os
import json
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), 'seedpulse.db')

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 1. Farmers table (Updated with language column)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS farmers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            phone TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            location TEXT NOT NULL,
            seed_variety TEXT,
            language TEXT NOT NULL DEFAULT 'ENG',
            registered_at TEXT NOT NULL
        )
    ''')
    
    # 2. Seed Varieties
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS varieties (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            type TEXT NOT NULL,
            description TEXT NOT NULL,
            days_to_maturity INTEGER,
            yield_potential TEXT,
            features TEXT
        )
    ''')
    
    # 3. Depots
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS depots (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            location TEXT NOT NULL,
            contact TEXT NOT NULL
        )
    ''')

    # 4. Depot Stock
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS depot_stock (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            depot_id INTEGER NOT NULL,
            variety_id INTEGER NOT NULL,
            quantity_bags INTEGER NOT NULL,
            FOREIGN KEY (depot_id) REFERENCES depots(id),
            FOREIGN KEY (variety_id) REFERENCES varieties(id),
            UNIQUE(depot_id, variety_id)
        )
    ''')

    # 5. Orders
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            farmer_phone TEXT NOT NULL,
            variety_name TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            depot_name TEXT NOT NULL,
            status TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    ''')

    # 6. Chat queries for analytics
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS chat_queries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            farmer_phone TEXT,
            variety_name TEXT,
            query_text TEXT NOT NULL,
            response_text TEXT NOT NULL,
            topic TEXT NOT NULL,
            language TEXT NOT NULL DEFAULT 'ENG',
            timestamp TEXT NOT NULL
        )
    ''')

    # 7. Live Market Prices
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS market_prices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            commodity TEXT UNIQUE NOT NULL,
            price_usd_tonne REAL NOT NULL,
            trend TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
    ''')

    # 8. Callback Requests (New Table matching production)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS callback_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            farmer_phone TEXT NOT NULL,
            category TEXT NOT NULL,
            details TEXT,
            status TEXT NOT NULL DEFAULT 'Pending',
            created_at TEXT NOT NULL
        )
    ''')

    conn.commit()
    seed_initial_data(conn)
    conn.close()

def seed_initial_data(conn):
    cursor = conn.cursor()
    
    # Check if we already have varieties
    cursor.execute("SELECT COUNT(*) FROM varieties")
    if cursor.fetchone()[0] == 0:
        varieties = [
            ("SC608", "Maize", "Very early maturing white maize hybrid. Excellent drought tolerance and stable yields in dry regions.", 110, "5 - 7 t/ha", json.dumps(["Drought tolerant", "Early maturing", "Good cob rot resistance"])),
            ("SC727", "Maize", "Late maturing white maize hybrid. Outstanding yield potential, excellent standing ability. Prefers high rainfall/irrigation.", 140, "10 - 15 t/ha", json.dumps(["Ultra-high yield", "Excellent lodging resistance", "Large cobs"])),
            ("SC513", "Maize", "Early maturing white maize hybrid. Reliable under heat and dry spells. Highly popular across Zimbabwe.", 120, "6 - 8 t/ha", json.dumps(["Heat tolerant", "Versatile", "Fast drying"])),
            ("SC Saga", "Soybean", "Medium maturing variety with high shattering resistance and great lodging resistance.", 125, "3.5 - 4.5 t/ha", json.dumps(["Shatter resistant", "High oil content", "Wide adaptability"])),
            ("SC Serena", "Wheat", "High yielding bread wheat variety with excellent rust resistance.", 115, "8 - 10 t/ha", json.dumps(["Disease resistant", "Excellent baking quality", "Strong straw"]))
        ]
        cursor.executemany("INSERT INTO varieties (name, type, description, days_to_maturity, yield_potential, features) VALUES (?, ?, ?, ?, ?, ?)", varieties)

    # Check if we have depots
    cursor.execute("SELECT COUNT(*) FROM depots")
    if cursor.fetchone()[0] == 0:
        depots = [
            ("Harare Depot", "1 Metcalfe Road, Stapleford, Harare", "+263 242 308041"),
            ("Bulawayo Depot", "18 Steelworks Road, Bulawayo", "+263 9 78001"),
            ("Gweru Depot", "24 Coventry Road, Light Industrial Sites, Gweru", "+263 54 221021"),
            ("Mutare Depot", "12 Park Road, Mutare", "+263 20 64412"),
            ("Masvingo Depot", "68 Industrial Road, Masvingo", "+263 39 262112")
        ]
        cursor.executemany("INSERT INTO depots (name, location, contact) VALUES (?, ?, ?)", depots)

        # Stock
        cursor.execute("SELECT id FROM depots")
        depot_ids = [r[0] for r in cursor.fetchall()]
        cursor.execute("SELECT id FROM varieties")
        var_ids = [r[0] for r in cursor.fetchall()]
        stock_entries = []
        for d_id in depot_ids:
            for v_id in var_ids:
                quantity = (d_id * v_id * 73) % 450 + 50
                stock_entries.append((d_id, v_id, quantity))
        cursor.executemany("INSERT OR IGNORE INTO depot_stock (depot_id, variety_id, quantity_bags) VALUES (?, ?, ?)", stock_entries)

    # Check if we have market prices
    cursor.execute("SELECT COUNT(*) FROM market_prices")
    if cursor.fetchone()[0] == 0:
        prices = [
            ("White Maize", 335.0, "UP", datetime.now().strftime("%Y-%m-%d")),
            ("Soybeans", 580.0, "UP", datetime.now().strftime("%Y-%m-%d")),
            ("Wheat", 420.0, "STABLE", datetime.now().strftime("%Y-%m-%d")),
            ("Sorghum", 280.0, "DOWN", datetime.now().strftime("%Y-%m-%d")),
            ("Groundnuts", 720.0, "UP", datetime.now().strftime("%Y-%m-%d"))
        ]
        cursor.executemany("INSERT INTO market_prices (commodity, price_usd_tonne, trend, updated_at) VALUES (?, ?, ?, ?)", prices)

    # Seed Farmers
    cursor.execute("SELECT COUNT(*) FROM farmers")
    if cursor.fetchone()[0] == 0:
        farmers = [
            ("+263771111111", "Tinashe Moyo", "Gweru", "SC608", "ENG", "2026-05-10 10:30:00"),
            ("+263772222222", "Chipo Mutasa", "Mazowe", "SC727", "SHO", "2026-05-15 14:20:00"),
            ("+263773333333", "Farai Hove", "Chinhoyi", "SC513", "NDE", "2026-06-01 09:15:00")
        ]
        cursor.executemany("INSERT INTO farmers (phone, name, location, seed_variety, language, registered_at) VALUES (?, ?, ?, ?, ?, ?)", farmers)

        orders = [
            ("+263771111111", "SC608", 20, "Gweru Depot", "Approved", "2026-06-02 11:00:00"),
            ("+263772222222", "SC727", 50, "Harare Depot", "Pending", "2026-06-14 15:30:00")
        ]
        cursor.executemany("INSERT INTO orders (farmer_phone, variety_name, quantity, depot_name, status, created_at) VALUES (?, ?, ?, ?, ?, ?)", orders)

        queries = [
            ("+263771111111", "SC608", "How deep should I plant SC608?", "For Maize SC608, plant at a depth of 5cm when soils are moist. If planting in dry soil (dry planting), place seeds 7.5cm deep.", "Planting", "ENG", "2026-06-03 14:05:00")
        ]
        cursor.executemany("INSERT INTO chat_queries (farmer_phone, variety_name, query_text, response_text, topic, language, timestamp) VALUES (?, ?, ?, ?, ?, ?, ?)", queries)

        callbacks = [
            ("+263772222222", "Germination Failure", "My SC727 in Mazowe only germinated 30% after 2 weeks.", "Pending", "2026-06-15 12:00:00")
        ]
        cursor.executemany("INSERT INTO callback_requests (farmer_phone, category, details, status, created_at) VALUES (?, ?, ?, ?, ?)", callbacks)

    conn.commit()

if __name__ == '__main__':
    # Force fresh init to reload updated columns
    if os.path.exists(DB_PATH):
        try:
            os.remove(DB_PATH)
        except OSError:
            pass
    init_db()
    print("Simulation Database initialized successfully.")
