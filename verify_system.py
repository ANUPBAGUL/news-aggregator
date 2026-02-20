#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Verification script to check if all system fixes are in place
"""

import os
import sys

def check_file_exists(filepath, description):
    """Check if a file exists"""
    if os.path.exists(filepath):
        print(f"  [OK] {description}")
        return True
    else:
        print(f"  [FAIL] {description} - MISSING")
        return False

def check_file_contains(filepath, text, description):
    """Check if a file contains specific text"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            if text in content:
                print(f"  [OK] {description}")
                return True
            else:
                print(f"  [FAIL] {description} - NOT FOUND")
                return False
    except Exception as e:
        print(f"  [FAIL] {description} - ERROR: {e}")
        return False

def main():
    print("\n" + "="*60)
    print("NEWS AGGREGATOR SYSTEM - VERIFICATION REPORT")
    print("="*60 + "\n")
    
    base_path = os.path.dirname(os.path.abspath(__file__))
    all_good = True
    
    # Check configuration files
    print("[1] Configuration Files")
    all_good &= check_file_exists(os.path.join(base_path, ".env"), ".env file")
    all_good &= check_file_contains(os.path.join(base_path, "config.py"), "LOG_LEVEL", "LOG_LEVEL in config.py")
    
    # Check main application files
    print("\n[2] Main Application Files")
    all_good &= check_file_exists(os.path.join(base_path, "main.py"), "main.py (API)")
    all_good &= check_file_exists(os.path.join(base_path, "tasks.py"), "tasks.py (Celery)")
    all_good &= check_file_exists(os.path.join(base_path, "database.py"), "database.py")
    all_good &= check_file_exists(os.path.join(base_path, "models.py"), "models.py")
    
    # Check collectors
    print("\n[3] Data Collectors")
    all_good &= check_file_exists(os.path.join(base_path, "collectors", "rss_collector.py"), "RSS Collector")
    all_good &= check_file_contains(
        os.path.join(base_path, "collectors", "rss_collector.py"),
        "def fetch_feed(self, url: str)",
        "RSS Collector - synchronous fetch_feed"
    )
    all_good &= check_file_exists(os.path.join(base_path, "collectors", "web_scraper.py"), "Web Scraper")
    
    # Check services
    print("\n[4] Services")
    all_good &= check_file_exists(os.path.join(base_path, "services", "deduplication.py"), "Deduplication Service")
    all_good &= check_file_exists(os.path.join(base_path, "services", "sentiment_analyzer.py"), "Sentiment Analyzer")
    all_good &= check_file_exists(os.path.join(base_path, "services", "relevance_scorer.py"), "Relevance Scorer")
    all_good &= check_file_exists(os.path.join(base_path, "services", "market_classifier.py"), "Market Classifier")
    all_good &= check_file_exists(os.path.join(base_path, "services", "sector_classifier.py"), "Sector Classifier")
    all_good &= check_file_exists(os.path.join(base_path, "services", "impact_scorer.py"), "Impact Scorer")
    all_good &= check_file_exists(os.path.join(base_path, "services", "alert_system.py"), "Alert System")
    all_good &= check_file_exists(os.path.join(base_path, "services", "circuit_breaker.py"), "Circuit Breaker")
    
    # Check startup scripts
    print("\n[5] Startup Scripts")
    all_good &= check_file_exists(os.path.join(base_path, "startup.py"), "startup.py")
    all_good &= check_file_exists(os.path.join(base_path, "run.py"), "run.py")
    all_good &= check_file_exists(os.path.join(base_path, "migrate.py"), "migrate.py")
    
    # Check documentation
    print("\n[6] Documentation")
    all_good &= check_file_exists(os.path.join(base_path, "QUICKSTART.md"), "QUICKSTART.md")
    all_good &= check_file_exists(os.path.join(base_path, "SYSTEM_FIXES.md"), "SYSTEM_FIXES.md")
    all_good &= check_file_exists(os.path.join(base_path, "README.md"), "README.md")
    
    # Check dependencies
    print("\n[7] Dependencies")
    all_good &= check_file_contains(
        os.path.join(base_path, "requirements.txt"),
        "requests==",
        "requests library in requirements.txt"
    )
    all_good &= check_file_contains(
        os.path.join(base_path, "requirements.txt"),
        "celery==",
        "celery in requirements.txt"
    )
    all_good &= check_file_contains(
        os.path.join(base_path, "requirements.txt"),
        "fastapi==",
        "fastapi in requirements.txt"
    )
    
    # Check stock data
    print("\n[8] Stock Data")
    all_good &= check_file_contains(
        os.path.join(base_path, "stocks_500.py"),
        "RELIANCE",
        "Real stocks in stocks_500.py"
    )
    all_good &= check_file_contains(
        os.path.join(base_path, "stocks_500.py"),
        "TCS",
        "TCS stock in stocks_500.py"
    )
    
    # Summary
    print("\n" + "="*60)
    if all_good:
        print("[SUCCESS] ALL CHECKS PASSED - System is ready to run!")
        print("="*60)
        print("\nNext steps:")
        print("1. Install dependencies: pip install -r requirements.txt")
        print("2. Run initialization: python run.py")
        print("3. Start services (see QUICKSTART.md)")
        print("\nFor detailed instructions, see QUICKSTART.md\n")
        return 0
    else:
        print("[FAILED] SOME CHECKS FAILED - Please review the issues above")
        print("="*60 + "\n")
        return 1

if __name__ == "__main__":
    sys.exit(main())
