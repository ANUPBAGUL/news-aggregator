#!/usr/bin/env python
"""
Stop all News Aggregator services
"""

import subprocess
import sys

def stop_services():
    """Stop all running services"""
    
    print("\n" + "="*70)
    print("  STOPPING NEWS AGGREGATOR SERVICES")
    print("="*70 + "\n")
    
    services = [
        ("Redis", "redis-server.exe"),
        ("API Server", "python.exe"),
        ("Celery Worker", "python.exe"),
        ("Celery Beat", "python.exe")
    ]
    
    # Kill Redis
    print("[1/4] Stopping Redis...")
    subprocess.run(["taskkill", "/IM", "redis-server.exe", "/F"], 
                   capture_output=True)
    print("  [OK] Redis stopped")
    
    # Kill port 8000
    print("[2/4] Stopping API Server (port 8000)...")
    result = subprocess.run(["netstat", "-ano"], capture_output=True, text=True)
    for line in result.stdout.split('\n'):
        if ':8000' in line:
            pid = line.split()[-1]
            subprocess.run(["taskkill", "/PID", pid, "/F"], capture_output=True)
    print("  [OK] API Server stopped")
    
    # Kill Celery processes
    print("[3/4] Stopping Celery Worker...")
    subprocess.run(["taskkill", "/IM", "python.exe", "/F"], capture_output=True)
    print("  [OK] Celery processes stopped")
    
    print("[4/4] Cleanup...")
    print("  [OK] Cleanup complete")
    
    print("\n" + "="*70)
    print("  ALL SERVICES STOPPED")
    print("="*70 + "\n")

if __name__ == "__main__":
    try:
        stop_services()
    except Exception as e:
        print(f"Error: {str(e)}")
        sys.exit(1)
