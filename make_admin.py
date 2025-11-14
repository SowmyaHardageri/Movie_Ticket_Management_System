#!/usr/bin/env python
"""
Script to make a user an admin
Usage: python make_admin.py <email>
"""
import mysql.connector
from mysql.connector import Error
import sys

DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '****',
    'database': 'dbms'
}

def make_admin(email):
    """Make a user an admin by email"""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        # Check if user exists
        cursor.execute("SELECT user_id, name, email, admin_access FROM Users WHERE email = %s", (email,))
        user = cursor.fetchone()
        
        if not user:
            print(f"Error: User with email '{email}' not found!")
            return False
        
        user_id, name, user_email, is_admin = user
        
        if is_admin:
            print(f"User '{name}' ({email}) is already an admin!")
            return True
        
        # Update user to admin
        cursor.execute("UPDATE Users SET admin_access = TRUE WHERE email = %s", (email,))
        conn.commit()
        
        print(f"Success! User '{name}' ({email}) is now an admin!")
        cursor.close()
        conn.close()
        return True
        
    except Error as e:
        print(f"Database error: {e}")
        return False

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python make_admin.py <email>")
        print("\nExample: python make_admin.py alice.j@example.com")
        sys.exit(1)
    
    email = sys.argv[1]
    make_admin(email)

