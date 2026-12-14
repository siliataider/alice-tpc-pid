#!/usr/bin/env bash
# Run the ALICE TPC PID RDataLoader benchmark. See README.md in this folder.
#
# The two loaders run in separate processes, so that each peak memory belongs to one loader.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DATA="$HERE/data"
RESULTS="$HERE/results"
cd "$HERE/.."

# Show which ROOT is used, so a wrong installation is noticed right away
python -c "import ROOT; print('ROOT', ROOT.__version__, 'from', ROOT.__file__)"

if [ ! -f "$DATA/SkimmedTree_UpdatednSigmaAndExpdEdx_LHC24ar_apass2_TPCSignal_50NN.root" ]; then
  echo "Missing data in $DATA: see the Data section of rdataloader-benchmark/README.md" >&2
  exit 1
fi

python repro_benchmark.py uproot | tee "$RESULTS/uproot.txt"
python repro_benchmark.py rdataloader | tee "$RESULTS/rdataloader.txt"
python "$HERE/summarize.py" "$RESULTS/uproot.txt" "$RESULTS/rdataloader.txt" > "$RESULTS/latest.json"
echo "results written to $RESULTS/latest.json"
