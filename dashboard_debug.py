#!/usr/bin/env python
"""
Debug Dashboard - Shows detailed connection info
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def check_database_debug():
    """Check PostgreSQL with detailed output"""
    print("\n[DEBUG] Checking Database Connection...")
    print("  Host: localhost")
    print("  Port: 5433")
    print("  Database: news_aggregator")
    print("  User: news_user")
    
    try:
        import psycopg2
        print("  [*] Attempting connection...")
        conn = psycopg2.connect(
            host='localhost',
            port=5433,
            database='news_aggregator',
            user='news_user',
            password='news_password',
            connect_timeout=1
        )
        print("  [✓] Connection successful!")
        conn.close()
        return True
    except Exception as e:
        print(f"  [✗] Connection failed!")
        print(f"  Exception type: {type(e).__name__}")
        print(f"  Exception message: {str(e)}")
        return False

def check_port():
    """Check if port 5433 is listening"""
    print("\n[DEBUG] Checking Port 5433...")
    import socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    result = sock.connect_ex(('localhost', 5433))
    sock.close()
    
    if result == 0:
        print("  [✓] Port 5433 is OPEN (PostgreSQL is listening)")
        return True
    else:
        print("  [✗] Port 5433 is CLOSED (PostgreSQL is NOT listening)")
        return False

def check_process():
    """Check if PostgreSQL process is running"""
    print("\n[DEBUG] Checking PostgreSQL Process...")
    import subprocess
    result = subprocess.run(['tasklist'], capture_output=True, text=True)
    
    if 'postgres' in result.stdout.lower():
        print("  [✓] PostgreSQL process is RUNNING")
        return True
    else:
        print("  [✗] PostgreSQL process is NOT running")
        return False

if __name__ == "__main__":
    print("\n" + "="*70)
    print("  DATABASE DEBUG DASHBOARD")
    print("="*70)
    
    port_open = check_port()
    process_running = check_process()
    db_connected = check_database_debug()
    
    print("\n" + "="*70)
    print("SUMMARY:")
    print(f"  Process Running: {'✓' if process_running else '✗'}")
    print(f"  Port Open: {'✓' if port_open else '✗'}")
    print(f"  Connected: {'✓' if db_connected else '✗'}")
    print("="*70 + "\n")
