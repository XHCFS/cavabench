"""noise of decoded B against original A
the gain and per-pixel sd clause of the fair rule
usage: pix_sd.py A.npy B.npy
prints the fitted gain of A and of B
and the median over pixels of B's noise sd over A's
both as twin_noise reports them"""
import os, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from noise_fit import diff_stats, line_fit

assert len(sys.argv) == 3, __doc__
m0, v0, _ = diff_stats(sys.argv[1], 50)
m1, v1, _ = diff_stats(sys.argv[2], 50)
print(f"gain={line_fit(m0, v0)[0]:.3f}->{line_fit(m1, v1)[0]:.3f} pix_sd_ratio_median={np.median(np.sqrt(v1[v0 > 0] / v0[v0 > 0])):.4f}")
