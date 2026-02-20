#!/usr/bin/env python3
"""Test enhanced symbol extraction"""

from content_processor import extract_symbols
from config import settings

test_cases = [
    "US stocks: Some US investors pivot to infrastructure amid broader AI selloff",
    "Oil rises to six-month high on concern over potential US-Iran conflict",
    "ICICI Prudential Life Insurance to focus on growing absolute VNB amid slump",
    "Reliance Industries Q3 earnings beat estimates",
    "TCS reports strong Q3 results",
    "Infosys and Wipro lead IT sector gains",
    "HDFC Bank announces dividend",
    "Axis Bank merger talks",
    "Bajaj Auto production surge",
    "Maruti Suzuki sales decline",
]

print("[*] Testing Enhanced Symbol Extraction\n")
for text in test_cases:
    symbols = extract_symbols(text)
    print(f"Text: {text[:60]}...")
    print(f"Symbols: {symbols if symbols else 'None'}\n")

print(f"\n[*] Total tracked symbols: {len(settings.TRACKED_SYMBOLS)}")
print(f"[*] Sample symbols: {list(settings.TRACKED_SYMBOLS)[:10]}")
