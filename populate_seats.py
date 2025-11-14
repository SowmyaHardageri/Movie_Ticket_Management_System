#!/usr/bin/env python
"""
Script to populate seats for all screens
Creates 15 Premium, 15 Normal, and 15 Recliner seats per screen
"""
import mysql.connector
from mysql.connector import Error

DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '****',
    'database': 'dbms'
}

def populate_seats():
    """Populate seats for all screens"""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        # Get all screens
        cursor.execute("SELECT screen_id FROM Screens")
        screens = cursor.fetchall()
        
        if not screens:
            print("No screens found in the database!")
            return
        
        total_seats_added = 0
        
        for (screen_id,) in screens:
            print(f"\nProcessing Screen ID: {screen_id}")
            
            # Check if seats already exist
            cursor.execute("SELECT COUNT(*) FROM Seats WHERE screen_id = %s", (screen_id,))
            existing_count = cursor.fetchone()[0]
            
            if existing_count > 0:
                print(f"  Screen {screen_id} already has {existing_count} seats. Skipping...")
                continue
            
            seats_added = 0
            
            # Add 15 Premium seats (Rows A-C, Seats 1-5)
            for row in ['A', 'B', 'C']:
                for seat_num in range(1, 6):
                    seat_number = f"{row}{seat_num}"
                    try:
                        cursor.execute("""
                            INSERT INTO Seats (screen_id, seat_number, seat_type, is_accessible)
                            VALUES (%s, %s, 'Premium', FALSE)
                        """, (screen_id, seat_number))
                        seats_added += 1
                    except Error as e:
                        if "Duplicate" not in str(e):
                            print(f"    Error adding seat {seat_number}: {e}")
            
            # Add 15 Normal seats (Rows D-F, Seats 1-5)
            for row in ['D', 'E', 'F']:
                for seat_num in range(1, 6):
                    seat_number = f"{row}{seat_num}"
                    try:
                        cursor.execute("""
                            INSERT INTO Seats (screen_id, seat_number, seat_type, is_accessible)
                            VALUES (%s, %s, 'Standard', FALSE)
                        """, (screen_id, seat_number))
                        seats_added += 1
                    except Error as e:
                        if "Duplicate" not in str(e):
                            print(f"    Error adding seat {seat_number}: {e}")
            
            # Add 15 Recliner seats (Rows G-I, Seats 1-5)
            for row in ['G', 'H', 'I']:
                for seat_num in range(1, 6):
                    seat_number = f"{row}{seat_num}"
                    try:
                        cursor.execute("""
                            INSERT INTO Seats (screen_id, seat_number, seat_type, is_accessible)
                            VALUES (%s, %s, 'Recliner', FALSE)
                        """, (screen_id, seat_number))
                        seats_added += 1
                    except Error as e:
                        if "Duplicate" not in str(e):
                            print(f"    Error adding seat {seat_number}: {e}")
            
            print(f"  Added {seats_added} seats to Screen {screen_id}")
            total_seats_added += seats_added
        
        conn.commit()
        cursor.close()
        conn.close()
        
        print(f"\n✅ Successfully added {total_seats_added} seats across {len(screens)} screens!")
        print("\nSeat Layout:")
        print("  Rows A-C: Premium (15 seats)")
        print("  Rows D-F: Standard/Normal (15 seats)")
        print("  Rows G-I: Recliner (15 seats)")
        
    except Error as e:
        print(f"Database error: {e}")
        if conn:
            conn.rollback()
            cursor.close()
            conn.close()

if __name__ == '__main__':
    print("=" * 50)
    print("Populating Seats for All Screens")
    print("=" * 50)
    populate_seats()

