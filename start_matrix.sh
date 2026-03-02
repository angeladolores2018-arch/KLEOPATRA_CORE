#!/bin/bash
echo "--- Φ_KLEOPATRA SOVEREIGN MATRIX STARTING ---"
source env/bin/activate
# Analiz motorunu doğru yolla çalıştır
python3 -c "import os; print(f'Logic Pool: {len(os.listdir(\"logic\"))} files synced.')"
echo "Status: Operational"
