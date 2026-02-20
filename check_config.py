#!/usr/bin/env python
# -*- coding: utf-8 -*-

import sys
import os
import socket

if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def check_service_running(host, port, service_name):
    """Check if a service is running on a given port"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(2)
        result = sock.connect_ex((host, port))
        sock.close()
        if result == 0:
            print(f"[OK] {service_name} is running on {host}:{port}")
            return True
        else:
            print(f"[FAIL] {service_name} is NOT running on {host}:{port}")
            return False
    except Exception as e:
        print(f"[FAIL] {service_name} check failed: {e}")
        return False

def check_env_file():
    """Check .env file exists and show current configuration"""
    print("\n" + "="*60)
    print("Environment Configuration")
    print("="*60)
    
    if not os.path.exists('.env'):
        print("[FAIL] .env file not found")
        return False
    
    print("[OK] .env file found")
    
    with open('.env', 'r') as f:
        lines = f.readlines()
    
    print("\nCurrent Configuration:")
    for line in lines:
        line = line.strip()
        if line and not line.startswith('#'):
            print(f"  {line}")
    
    return True

def check_services():
    """Check which services are running"""
    print("\n" + "="*60)
    print("Service Status")
    print("="*60)
    
    services = [
        ('127.0.0.1', 5432, 'PostgreSQL'),
        ('127.0.0.1', 6379, 'Redis'),
        ('127.0.0.1', 8000, 'FastAPI (if running)'),
    ]
    
    running = {}
    for host, port, name in services:
        running[name] = check_service_running(host, port, name)
    
    return running

def check_docker():
    """Check if Docker is available"""
    print("\n" + "="*60)
    print("Docker Status")
    print("="*60)
    
    try:
        import subprocess
        result = subprocess.run(['docker', '--version'], capture_output=True, text=True, timeout=2)
        if result.returncode == 0:
            print(f"[OK] Docker is installed: {result.stdout.strip()}")
            
            result = subprocess.run(['docker', 'ps', '--format', '{{.Names}}'], capture_output=True, text=True, timeout=2)
            containers = result.stdout.strip().split('\n') if result.stdout.strip() else []
            
            if containers:
                print(f"[OK] Running containers: {', '.join(containers)}")
            else:
                print("[WARN] No Docker containers running")
            
            return True
        else:
            print("[FAIL] Docker is not installed")
            return False
    except Exception as e:
        print(f"[FAIL] Docker check failed: {e}")
        return False

def main():
    print("\n" + "="*60)
    print("News Aggregator - Configuration Check")
    print("="*60)
    
    check_env_file()
    running = check_services()
    check_docker()
    
    print("\n" + "="*60)
    print("Summary & Recommendations")
    print("="*60)
    
    postgres_running = running.get('PostgreSQL', False)
    redis_running = running.get('Redis', False)
    
    if not postgres_running and not redis_running:
        print("\n[FAIL] Neither PostgreSQL nor Redis are running!")
        print("\nOptions:")
        print("1. Start services manually:")
        print("   - PostgreSQL: Start PostgreSQL service")
        print("   - Redis: Start Redis service")
        print("\n2. Use Docker Compose (if available):")
        print("   - docker-compose up -d")
        print("\n3. Check docker-compose.yml for service configuration")
        return 1
    
    if not postgres_running:
        print("\n[FAIL] PostgreSQL is not running")
        print("   Start PostgreSQL service or use: docker-compose up -d postgres")
        return 1
    
    if not redis_running:
        print("\n[FAIL] Redis is not running")
        print("   Start Redis service or use: docker-compose up -d redis")
        return 1
    
    print("\n[OK] All required services are running!")
    print("\nNext steps:")
    print("1. Verify database credentials in .env")
    print("2. Run: python init_system.py")
    print("3. Run: python test_system.py")
    print("4. Run: python start_system.py")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
