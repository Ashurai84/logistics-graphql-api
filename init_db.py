import sqlite3

def init_db():
    conn = sqlite3.connect('logistics.db')
    cursor = conn.cursor()

    # Create tables
    cursor.executescript('''
        DROP TABLE IF EXISTS tracking_updates;
        DROP TABLE IF EXISTS assignments;
        DROP TABLE IF EXISTS shipments;
        DROP TABLE IF EXISTS drivers;
        DROP TABLE IF EXISTS warehouses;

        CREATE TABLE shipments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sender_name TEXT,
            receiver_name TEXT,
            origin TEXT,
            destination TEXT,
            status TEXT
        );

        CREATE TABLE drivers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            phone TEXT,
            vehicle_number TEXT,
            availability_status TEXT
        );

        CREATE TABLE warehouses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            location TEXT
        );

        CREATE TABLE tracking_updates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            shipment_id INTEGER,
            location TEXT,
            timestamp TEXT,
            status TEXT,
            FOREIGN KEY(shipment_id) REFERENCES shipments(id)
        );

        CREATE TABLE assignments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            shipment_id INTEGER UNIQUE,
            driver_id INTEGER,
            assigned_date TEXT,
            FOREIGN KEY(shipment_id) REFERENCES shipments(id),
            FOREIGN KEY(driver_id) REFERENCES drivers(id)
        );
    ''')

    # Insert dummy data
    cursor.executescript('''
        INSERT INTO drivers (name, phone, vehicle_number, availability_status) 
        VALUES ('John Doe', '123-456-7890', 'XYZ-1234', 'available'),
               ('Jane Smith', '987-654-3210', 'ABC-9876', 'busy'),
               ('Mike Johnson', '555-555-5555', 'DEF-5678', 'available');

        INSERT INTO shipments (sender_name, receiver_name, origin, destination, status)
        VALUES ('Amazon', 'Alice', 'New York', 'Boston', 'created'),
               ('Apple', 'Bob', 'California', 'Texas', 'created');

        INSERT INTO warehouses (name, location)
        VALUES ('Central Hub', 'New York'),
               ('West Coast Depot', 'California');
    ''')

    conn.commit()
    conn.close()
    print("Database initialized successfully with test data.")

if __name__ == '__main__':
    init_db()
