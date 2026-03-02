#!/usr/bin/env python3
"""
PTN Agent Scheduler - Runs agents periodically
Run: python3 ptn_agent_scheduler.py
"""
import time, subprocess
from pathlib import Path
from datetime import datetime

AGENTS_TO_RUN = [
    "/Volumes/ssd4tb/PTN_CORE/ptn_agent_activation.py",
    "/Volumes/ssd4tb/PTN_CORE/ptn_revenue_tracker.py"
]

def run_agent(agent_path):
    """Run an agent script"""
    try:
        result = subprocess.run(
            ["python3", str(agent_path)],
            capture_output=True,
            text=True,
            timeout=30
        )
        print(f"[{datetime.now().strftime('%H:%M:%S')}] {Path(agent_path).name}: {'OK' if result.returncode == 0 else 'FAIL'}")
        return result.returncode == 0
    except Exception as e:
        print(f"[ERROR] {agent_path}: {e}")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("PTN AGENT SCHEDULER - RUNNING")
    print("Interval: 5 minutes")
    print("Press Ctrl+C to stop")
    print("=" * 60)
    
    iteration = 0
    try:
        while True:
            iteration += 1
            print(f"\n[Iteration {iteration}] Running agents...")
            
            for agent in AGENTS_TO_RUN:
                run_agent(agent)
            
            print(f"Next run in 5 minutes...")
            time.sleep(300)  # 5 minutes
            
    except KeyboardInterrupt:
        print("\nScheduler stopped.")
import os
os.system("python3 /Volumes/ssd4tb/PTN_CORE/ptn_chimera_hybrid_engine.py")

import os
os.system('python3 /Volumes/ssd4tb/PTN_CORE/ptn_chimera_hybrid_engine_v2.py')

import os
os.system('python3 /Volumes/ssd4tb/PTN_CORE/ptn_chimera_hybrid_engine_v3.py')

import os
os.system('python3 /Volumes/ssd4tb/PTN_CORE/ptn_chimera_hybrid_engine_v4.py')

import os
os.system('python3 /Volumes/ssd4tb/PTN_CORE/ptn_chimera_hybrid_engine_v5.py')

import os
os.system('python3 /Volumes/ssd4tb/PTN_CORE/ptn_chimera_hybrid_engine_v6.py')

import os
os.system('python3 /Volumes/ssd4tb/PTN_CORE/ptn_chimera_hybrid_engine_v7.py')

import os
os.system('python3 /Volumes/ssd4tb/PTN_CORE/ptn_typhon_hybrid_engine.py')

import os
os.system('python3 /Volumes/ssd4tb/PTN_CORE/ptn_hydra_hybrid_engine.py')

import os
os.system('python3 /Volumes/ssd4tb/PTN_CORE/ptn_iris_prism_engine.py')

import os
os.system('python3 /Volumes/ssd4tb/PTN_CORE/ptn_sphinx_hybrid_synthesis.py')

import os
os.system('python3 /Volumes/ssd4tb/PTN_CORE/ptn_sakura_dream_engine.py')

import os
os.system('python3 /Volumes/ssd4tb/PTN_CORE/ptn_nereus_ocean_engine.py')
