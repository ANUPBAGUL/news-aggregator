#!/usr/bin/env python
"""Quick Test Runner - Execute All Verification Tests"""

import subprocess
import sys
from datetime import datetime

def run_test(script_name, description):
    """Run a test script and report results"""
    print(f"\n{'='*70}")
    print(f"Running: {description}")
    print(f"Script: {script_name}")
    print(f"{'='*70}")
    
    try:
        result = subprocess.run([sys.executable, script_name], capture_output=False)
        return result.returncode == 0
    except Exception as e:
        print(f"Error running {script_name}: {e}")
        return False

def main():
    print(f"\n{'='*70}")
    print(f"NEWS AGGREGATOR - COMPLETE SYSTEM TEST SUITE")
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*70}")
    
    tests = [
        ("system_review.py", "System Review - All Components"),
        ("verify_sprint1.py", "Sprint 1 - Foundation & Stability"),
        ("verify_sprint2.py", "Sprint 2 - Market News Classification"),
        ("verify_sprint3.py", "Sprint 3 - Sector News Classification"),
        ("verify_sprint4.py", "Sprint 4 - Intelligence & Alerts"),
    ]
    
    results = []
    for script, description in tests:
        passed = run_test(script, description)
        results.append((description, passed))
    
    # Summary
    print(f"\n{'='*70}")
    print(f"TEST SUMMARY")
    print(f"{'='*70}")
    
    passed_count = sum(1 for _, passed in results if passed)
    total_count = len(results)
    
    for description, passed in results:
        status = "✓ PASSED" if passed else "✗ FAILED"
        print(f"{status}: {description}")
    
    print(f"\n{'='*70}")
    print(f"TOTAL: {passed_count}/{total_count} test suites passed")
    print(f"Completed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*70}")
    
    if passed_count == total_count:
        print("\n✓ ALL TESTS PASSED - SYSTEM IS COMPLETE AND PRODUCTION READY")
        return 0
    else:
        print(f"\n✗ {total_count - passed_count} TEST SUITE(S) FAILED")
        return 1

if __name__ == "__main__":
    sys.exit(main())
