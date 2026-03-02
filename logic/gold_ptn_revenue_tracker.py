#!/usr/bin/env python3
"""
PTN Revenue Tracker - Monitors all revenue streams
Run: python3 ptn_revenue_tracker.py
"""
import json, time
from pathlib import Path
from datetime import datetime, timezone

PTN_ROOT = Path("/Volumes/ssd4tb")
RECEIPTS_DIR = PTN_ROOT / "PTN_ECONOMY" / "RECEIPTS"
REVENUE_LOG = PTN_ROOT / "PTN_ECONOMY" / "revenue_log.json"

def track_revenue():
    """Track all revenue sources"""
    total_revenue = 0.0
    receipt_count = 0
    
    if RECEIPTS_DIR.exists():
        for receipt_file in RECEIPTS_DIR.glob("*.json"):
            try:
                receipt = json.loads(receipt_file.read_text())
                amount = receipt.get("amount", {})
                if isinstance(amount, dict):
                    total_revenue += amount.get("gross", 0)
                else:
                    total_revenue += float(amount)
                receipt_count += 1
            except:
                pass
    
    log_entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "total_revenue_eur": round(total_revenue, 2),
        "receipt_count": receipt_count,
        "status": "ACTIVE" if receipt_count > 0 else "WAITING"
    }
    
    # Append to log
    logs = []
    if REVENUE_LOG.exists():
        try:
            logs = json.loads(REVENUE_LOG.read_text())
        except:
            logs = []
    
    logs.append(log_entry)
    
    # Keep last 100 entries
    logs = logs[-100:]
    
    REVENUE_LOG.write_text(json.dumps(logs, indent=2), encoding="utf-8")
    
    return log_entry

if __name__ == "__main__":
    print("=" * 60)
    print("PTN REVENUE TRACKER")
    print("=" * 60)
    
    result = track_revenue()
    
    print(f"Total Revenue: EUR {result['total_revenue_eur']}")
    print(f"Receipts: {result['receipt_count']}")
    print(f"Status: {result['status']}")
    print("=" * 60)
