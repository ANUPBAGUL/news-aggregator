#!/usr/bin/env python
"""
Start all News Aggregator services in separate terminals
"""

import subprocess
import sys
import os
import time

def start_services():
    """Start all services in separate terminals"""
    
    project_dir = "d:\\Projects\\News agreegator"
    os.chdir(project_dir)
    
    print("\n" + "="*70)
    print("  STARTING NEWS AGGREGATOR SERVICES")
    print("="*70 + "\n")
    
    services = [
        {
            "name": "Redis",
            "cmd": ["E:\\Redis-x64-3.0.504\\redis-server.exe"],
            "title": "Redis"
        },
        {
            "name": "API Server",
            "cmd": ["cmd", "/k", "cd /d d:\\Projects\\News agreegator && python main.py"],
            "title": "API Server"
        },
        {
            "name": "Celery Worker",
            "cmd": ["cmd", "/k", "cd /d d:\\Projects\\News agreegator && python -m celery -A tasks worker --loglevel=info"],
            "title": "Celery Worker"
        },
        {
            "name": "Celery Beat",
            "cmd": ["cmd", "/k", "cd /d d:\\Projects\\News agreegator && python -m celery -A tasks beat --loglevel=info"],
            "title": "Celery Beat"
        }
    ]
    
    for i, service in enumerate(services, 1):
        print(f"[{i}/{len(services)}] Starting {service['name']}...")
        try:
            subprocess.Popen(service["cmd"])
            time.sleep(2)
        except Exception as e:
            print(f"  Error: {str(e)}")
    
    print("\n" + "="*70)
    print("  ALL SERVICES STARTED")
    print("="*70 + "\n")
    
    print("Services running:")
    print("  - Redis: http://localhost:6379")
    print("  - API: http://localhost:8000")
    print("  - Docs: http://localhost:8000/docs")
    print("  - Health: http://localhost:8000/health")
    print("\nTest endpoints:")
    print("  curl http://localhost:8000/health")
    print("  curl http://localhost:8000/sources")
    print("  curl http://localhost:8000/sectors")
    print("\n" + "="*70 + "\n")

if __name__ == "__main__":
    try:
        start_services()
    except KeyboardInterrupt:
        print("\nShutdown requested")
        sys.exit(0)
    except Exception as e:
        print(f"Error: {str(e)}")
        sys.exit(1)
