"""
Cabot Financial Customer Management Application Launcher
Run this script to start the web server on http://127.0.0.1:5000
"""
from app import create_app

app = create_app()

if __name__ == '__main__':
    print("=" * 65)
    print(" Cabot Financial - Customer Account Management System")
    print(" Persistent SQLite Database: cabot_financial.db")
    print(" Running on: http://127.0.0.1:5000")
    print("=" * 65)
    app.run(host='127.0.0.1', port=5000, debug=True)
