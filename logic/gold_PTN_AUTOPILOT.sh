#!/bin/bash
echo "🛡️ PTN HIVE AUTOPILOT: ACTIVE"
echo "PRESS [CTRL+C] TO STOP THE HUNT."
echo "------------------------------------------------"

while true; do
    echo "[$(date '+%H:%M:%S')] 🧠 Syncing Neural Core..."
    /Volumes/ssd4tb/PTN_CORE/PTN_ENV/bin/python3 /Volumes/ssd4tb/PTN_CORE/PTN_SYSTEM/FUSION/fusion_engine.py
    
    cp /Volumes/ssd4tb/PTN_CORE/PTN_STATE/ptn_ai_consciousness.json /Volumes/ssd4tb/PTN_CORE/PTN_STATE/war_report.json
    
    # 3. KISA BEKLEME (Anti-Spam)
    echo "[$(date '+%H:%M:%S')] 👁️  Scanning for Whales..."
    sleep 30
done
