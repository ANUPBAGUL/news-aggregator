#!/usr/bin/env python
"""
Comprehensive startup script for News Aggregator System
Starts API, Celery Worker, and Celery Beat in separate processes
"""

import subprocess
import sys
import time
import os
import signal
from pathlib import Path

class ServiceManager:
    def __init__(self):
        self.processes = []
        self.base_dir = Path(__file__).parent
    
    def start_api(self):
        """Start FastAPI server"""
        print("\n" + "="*50)
        print("Starting FastAPI Server...")
        print("="*50)
        
        cmd = [sys.executable, "main.py"]
        try:
            proc = subprocess.Popen(
                cmd,
                cwd=self.base_dir,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1
            )
            self.processes.append(("API", proc))
            print("✓ API process started (PID: {})".format(proc.pid))
            return True
        except Exception as e:
            print(f"❌ Failed to start API: {e}")
            return False
    
    def start_celery_worker(self):
        """Start Celery worker"""
        print("\n" + "="*50)
        print("Starting Celery Worker...")
        print("="*50)
        
        cmd = [
            sys.executable, "-m", "celery",
            "-A", "tasks",
            "worker",
            "--loglevel=info",
            "--concurrency=2"
        ]
        try:
            proc = subprocess.Popen(
                cmd,
                cwd=self.base_dir,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1
            )
            self.processes.append(("Celery Worker", proc))
            print("✓ Celery Worker process started (PID: {})".format(proc.pid))
            return True
        except Exception as e:
            print(f"❌ Failed to start Celery Worker: {e}")
            return False
    
    def start_celery_beat(self):
        """Start Celery Beat scheduler"""
        print("\n" + "="*50)
        print("Starting Celery Beat Scheduler...")
        print("="*50)
        
        cmd = [
            sys.executable, "-m", "celery",
            "-A", "tasks",
            "beat",
            "--loglevel=info"
        ]
        try:
            proc = subprocess.Popen(
                cmd,
                cwd=self.base_dir,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1
            )
            self.processes.append(("Celery Beat", proc))
            print("✓ Celery Beat process started (PID: {})".format(proc.pid))
            return True
        except Exception as e:
            print(f"❌ Failed to start Celery Beat: {e}")
            return False
    
    def monitor_processes(self):
        """Monitor running processes and restart if needed"""
        print("\n" + "="*50)
        print("System Running - Monitoring Processes")
        print("="*50)
        print("\nPress Ctrl+C to stop all services\n")
        
        try:
            while True:
                for name, proc in self.processes:
                    if proc.poll() is not None:
                        print(f"⚠ {name} process died (exit code: {proc.returncode})")
                        print(f"  Attempting to restart {name}...")
                        
                        if name == "API":
                            self.start_api()
                        elif name == "Celery Worker":
                            self.start_celery_worker()
                        elif name == "Celery Beat":
                            self.start_celery_beat()
                
                time.sleep(5)
        except KeyboardInterrupt:
            print("\n\nShutdown signal received...")
            self.stop_all()
    
    def stop_all(self):
        """Stop all running processes"""
        print("\nStopping all services...")
        
        for name, proc in self.processes:
            try:
                print(f"  Stopping {name}...", end=" ")
                proc.terminate()
                try:
                    proc.wait(timeout=5)
                    print("✓")
                except subprocess.TimeoutExpired:
                    print("(force killing)")
                    proc.kill()
                    proc.wait()
            except Exception as e:
                print(f"❌ Error stopping {name}: {e}")
        
        print("\n✓ All services stopped")
    
    def run(self):
        """Start all services"""
        print("\n" + "="*60)
        print("News Aggregator System - Startup")
        print("="*60)
        
        # Check initialization
        print("\nRunning system checks...")
        try:
            from database import engine
            from sqlalchemy import text
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            print("✓ Database ready")
        except Exception as e:
            print(f"❌ Database not ready: {e}")
            print("   Run: python init_system.py")
            return 1
        
        try:
            import redis
            from config import settings
            r = redis.Redis.from_url(settings.REDIS_URL, socket_connect_timeout=2)
            r.ping()
            print("✓ Redis ready")
        except Exception as e:
            print(f"❌ Redis not ready: {e}")
            return 1
        
        # Start services
        if not self.start_api():
            return 1
        
        time.sleep(2)
        
        if not self.start_celery_worker():
            self.stop_all()
            return 1
        
        time.sleep(2)
        
        if not self.start_celery_beat():
            self.stop_all()
            return 1
        
        print("\n✓ All services started successfully!")
        print("\nAPI available at: http://localhost:8000")
        print("API docs at: http://localhost:8000/docs")
        
        # Monitor processes
        self.monitor_processes()
        return 0

def main():
    manager = ServiceManager()
    return manager.run()

if __name__ == "__main__":
    sys.exit(main())
