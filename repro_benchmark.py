import os
import resource
import time

import numpy as np
import torch
from loader import load_tree


ttree_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                          "data/SkimmedTree_UpdatednSigmaAndExpdEdx_LHC24ar_apass2_TPCSignal_50NN.root")
FEATURES = ["fFt0Occ", "fHadronicRate", "fInvDeDxExpTPC", "fMass", "fNormMultTPC",
            "fNormNClustersTPC", "fPhi", "fSigned1Pt", "fTPCInnerParam", "fTgl"]
TARGETS = ["fTPCSignal"]
COLS = FEATURES + TARGETS
BATCH_SIZE = 262144
EPOCHS = 10

peak_rss = lambda: resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024 ** 2
baseline_rss = peak_rss()
results = []

# ----------------------------------------------------------------- uproot
t0 = time.perf_counter()
_, array = load_tree(num_workers=1).load(
    ttree_path,
    use_vars=FEATURES + TARGETS,
    key="O2tpcskimv0tree",
    load_latest=True,
    dtype=np.float32,
)

tensor = torch.from_numpy(array)
uproot_setup = time.perf_counter() - t0

uproot_epochs = []
for epoch in range(EPOCHS):
    t = time.perf_counter()
    for begin in range(0, len(tensor), BATCH_SIZE):
        batch = tensor[begin:begin + BATCH_SIZE]
        x = batch[:, :len(FEATURES)].contiguous()
        y = batch[:, len(FEATURES):].contiguous()
    uproot_epochs.append(time.perf_counter() - t)
results.append(("uproot (in memory)", uproot_setup, uproot_epochs, peak_rss()))

# ----------------------------------------------------------------- summary
print(f"\n{7256529} rows x {len(COLS)} cols, batch {BATCH_SIZE}, {EPOCHS} epochs, baseline RSS {baseline_rss:.2f} GiB")
print(f"{'':22s} {'setup':>8s} " + " ".join(f"{'ep' + str(i + 1):>8s}" for i in range(EPOCHS))
      + f" {'total':>8s} {'peakRSS':>8s}")
for name, setup, epochs, rss in results:
    print(f"{name:22s} {setup:8.2f} " + " ".join(f"{e:8.2f}" for e in epochs)
          + f" {setup + sum(epochs):8.2f} {rss:7.2f}G")
