#!/usr/bin/env python3
"""
AI Budgeting Advisor - Quick Start Script
Run this file to start the application
"""

import os
import sys
import subprocess

def main():
    print("=" * 60)
    print("🎯 AI Budgeting & Shopping Advisor")
    print("=" * 60)
    print()
    
    # Check if requirements are installed
    try:
        import flask
        print("✓ Flask is installed")
    except ImportError:
        print("❌ Flask not found. Installing dependencies...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✓ Dependencies installed")
    
    # Initialize database
    print("\n📦 Initializing database...")
    import database as db
    db.init_db()
    print("✓ Database ready")
    
    # Start the application
    print("\n🚀 Starting application...")
    print("=" * 60)
    print("🌐 Application will be available at:")
    print("   http://localhost:5000")
    print("   http://127.0.0.1:5000")
    print()
    print("📝 Press Ctrl+C to stop the server")
    print("=" * 60)
    print()
    
    # Import and run the app
    from app import app
    app.run(debug=True, host='0.0.0.0', port=5000)

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Shutting down gracefully...")
        print("Thank you for using AI Budgeting Advisor!")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nPlease check README.md for troubleshooting.")
        sys.exit(1)
