#!/usr/bin/env python
import subprocess
import sys

def run_command(cmd):
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        return result.returncode == 0, result.stdout, result.stderr
    except Exception as e:
        return False, "", str(e)

def setup_postgres():
    print("\n" + "="*50)
    print("PostgreSQL Setup for News Aggregator")
    print("="*50 + "\n")
    
    print("Creating database user 'news_user'...")
    success, out, err = run_command('psql -U postgres -c "CREATE USER news_user WITH PASSWORD \'news_password\';"')
    if success or "already exists" in err:
        print("[OK] User created or already exists")
    else:
        print(f"[ERROR] Failed to create user: {err}")
        return False
    
    print("Creating database 'news_aggregator'...")
    success, out, err = run_command('psql -U postgres -c "CREATE DATABASE news_aggregator OWNER news_user;"')
    if success or "already exists" in err:
        print("[OK] Database created or already exists")
    else:
        print(f"[ERROR] Failed to create database: {err}")
        return False
    
    print("Granting privileges...")
    success, out, err = run_command('psql -U postgres -c "GRANT ALL PRIVILEGES ON DATABASE news_aggregator TO news_user;"')
    if success:
        print("[OK] Privileges granted")
    else:
        print(f"[ERROR] Failed to grant privileges: {err}")
        return False
    
    print("\nVerifying setup...")
    success, out, err = run_command('psql -U news_user -d news_aggregator -c "SELECT 1;"')
    if success:
        print("[OK] Connection successful!")
        print("\n" + "="*50)
        print("Setup Complete!")
        print("="*50)
        print("Database: news_aggregator")
        print("User: news_user")
        print("Password: news_password")
        print("Host: localhost")
        print("Port: 5432")
        print("="*50 + "\n")
        return True
    else:
        print(f"[ERROR] Connection failed: {err}")
        return False

if __name__ == "__main__":
    success = setup_postgres()
    sys.exit(0 if success else 1)
