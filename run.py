#!/usr/bin/env python
"""
Simple script to run the Flask application
"""
from app import app

if __name__ == '__main__':
    print("=" * 50)
    print("Movie Ticket Management System - Web Application")
    print("=" * 50)
    print("\nStarting server...")
    print("Access the application at: http://localhost:5000")
    print("\nPress CTRL+C to stop the server")
    print("=" * 50)
    app.run(debug=True, host='0.0.0.0', port=5000)

