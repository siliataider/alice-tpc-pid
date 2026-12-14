# ALICE TPC PID: training data loading

Data loading of the ALICE TPC PID calibration training (parameterized NN), by Christian Sonnabend:
the whole TTree is read into memory with uproot (`loader.py`), then the training loop slices it into
batches of PyTorch tensors.

`repro_benchmark.py` times that path: the initial load, then 10 epochs over 7,256,529 rows x 11 float
columns in batches of 262,144, and reports the peak memory.

The ROOT `RDataLoader` version is on the
[`rdataloader` branch](https://github.com/siliataider/alice-tpc-pid/tree/rdataloader/rdataloader-benchmark).

## Run

Put `SkimmedTree_UpdatednSigmaAndExpdEdx_LHC24ar_apass2_TPCSignal_50NN.root` in `data/`, then:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install numpy pandas "uproot>=5.7" awkward xxhash torch
python repro_benchmark.py
```
