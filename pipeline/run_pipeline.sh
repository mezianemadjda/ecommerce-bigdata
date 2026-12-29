#!/usr/bin/env bash
# Relance tout le pipeline. Usage : bash pipeline/run_pipeline.sh [pourcentage]
set -euo pipefail
cd "$(dirname "$0")/.."
DATA_DIR="${DATA_DIR:-data}"
RAW="$DATA_DIR/raw/2019-Oct.csv"

if [ -f "$RAW" ] && [ ! -d "$DATA_DIR/sample" -o -n "${1:-}" ]; then
  python pipeline/sample.py "$RAW" --percent "${1:-5}"
fi
if [ -d "$DATA_DIR/sample" ]; then
  python pipeline/etl.py "$DATA_DIR/sample"
else
  echo "Pas de données publiques : lancer python pipeline/download.py"
fi
python pipeline/ingest_app.py
