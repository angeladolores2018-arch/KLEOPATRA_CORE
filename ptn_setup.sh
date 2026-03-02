#!/bin/bash
# PTN Stable Architecture Installer
# v1.0 - Yusuf Sen

SSD_BASE="/Volumes/ssd4tb/PTN"

# 1️⃣ Ana dizinler
DIRS=("CORE" "WORK" "DATA" "OUTPUT" "LOGS")

echo "📁 Creating PTN folder structure in $SSD_BASE..."
mkdir -p "$SSD_BASE"

for d in "${DIRS[@]}"; do
    mkdir -p "$SSD_BASE/$d"
    chmod 755 "$SSD_BASE/$d"
    echo "✅ $d created"
done

# 2️⃣ Sınırlı alt dizinler
mkdir -p "$SSD_BASE/WORK/projects"
mkdir -p "$SSD_BASE/DATA/models"
mkdir -p "$SSD_BASE/OUTPUT/reports"
chmod 755 "$SSD_BASE/WORK/projects" "$SSD_BASE/DATA/models" "$SSD_BASE/OUTPUT/reports"

# 3️⃣ Manifest.json oluştur
MANIFEST="$SSD_BASE/MANIFEST.json"
cat << EOF > "$MANIFEST"
{
  "version": "1.0",
  "created": "$(date -u +"%Y-%m-%dT%H:%M:%SZ")",
  "dirs": ["CORE","WORK","DATA","OUTPUT","LOGS"],
  "WORK": {"allowed_types": [".py",".md",".json"], "depth": 3},
  "DATA": {"allowed_types": [".h5",".pt",".json"], "depth": 2},
  "OUTPUT": {"allowed_types": [".json",".csv",".txt"], "depth": 2},
  "LOGS": {"allowed_types": [".log",".txt"], "depth": 1}
}
EOF

echo "📄 Manifest created at $MANIFEST"

# 4️⃣ Sabit izinler
chmod 644 "$MANIFEST"

echo -e "\033[92m✅ PTN Stable Architecture is READY!\033[0m"
