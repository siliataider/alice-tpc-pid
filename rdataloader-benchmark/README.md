# ALICE TPC PID: RDataLoader benchmark

Original training data loading by Christian Sonnabend (ALICE), on the `main` branch.

This `rdataloader` branch contains only the changes needed to load the same data with ROOT's
[`RDataLoader`](https://root.cern/doc/master/group__Py__ML.html), plus this folder. To see them:

```bash
git diff -w main...rdataloader -- repro_benchmark.py
```

Part of [rdataloader-benchmarks](https://github.com/siliataider/rdataloader-benchmarks).

## What is compared

Both loaders feed the same PyTorch training loop with 7,256,529 rows x 11 float32 columns (10 features,
1 target) read from a TTree, in batches of 262,144 rows, without shuffling, for 10 epochs:

- **uproot (in memory)**: `loader.py` reads the whole TTree into a NumPy array, the loop slices it into
  batches.
- **RDataLoader eager**: `ROOT.Experimental.ML.RDataLoader(..., load_eager=True)` reads the TTree into
  memory during the first epoch and serves the batches with `as_torch()`.

`repro_benchmark.py` reports the setup time, the time of every epoch and the peak memory (RSS). The
first epoch of RDataLoader includes the read of the file.

## Data

The data is not distributed with this repository. Put this file in `rdataloader-benchmark/data/`:

| File | Size | Where to get it |
|---|---|---|
| `SkimmedTree_UpdatednSigmaAndExpdEdx_LHC24ar_apass2_TPCSignal_50NN.root` | 1.0 GB | ALICE TPC PID calibration skim, ask the ALICE TPC PID group |

## Run

```bash
git clone -b rdataloader https://github.com/siliataider/alice-tpc-pid.git
cd alice-tpc-pid
python3 -m venv .venv
source .venv/bin/activate
pip install -r rdataloader-benchmark/requirements.txt
# put the data file in rdataloader-benchmark/data/
./rdataloader-benchmark/run.sh
```

`run.sh` runs each loader in its own process, so that each peak memory belongs to one loader, and
writes the numbers to `rdataloader-benchmark/results/latest.json`. To run a single loader:
`python repro_benchmark.py uproot` or `python repro_benchmark.py rdataloader`.

## Results

Run on 2026-12-14 with ROOT 6.42.00 (`pip install root`), Python 3.13, CPU only, 11th Gen Intel Core
i5-11500 (12 cores, 31 GB RAM):

| Loader | Setup [s] | Epoch 1 [s] | Later epochs [s] | Total, 10 epochs [s] | Peak RSS |
|---|---|---|---|---|---|
| uproot (in memory) | 2.16 | 0.06 | 0.05 | 2.68 | 0.78 GB |
| RDataLoader eager | 0.54 | 3.84 | 0.05 | 4.79 | 0.97 GB |

After the first epoch, an epoch takes the same 0.05 s with both loaders. The difference is the initial
read of the TTree: 2.2 s with uproot (setup), 4.4 s with RDataLoader (setup plus epoch 1).

`import ROOT` with the pip wheel prints a warning that the distribution is in alpha stage, and
`ERROR in cling::CIFactory::createCI(): cannot extract standard library include paths!`. Neither affects
this benchmark.
