"""processor time of our lossless program and of JPEG XL in FFmpeg on the same frames
one line per recording and codec: name codec pixels bytes encode_seconds decode_seconds exact
usage: speed.py WORKER OF"""
import csv, os, subprocess, sys, tempfile
import numpy as np

B, D, PIX = os.path.abspath("analysis/nbl"), os.path.abspath("data") + "/", 4_000_000

def cpu(cmd, src=None, dst=None):
    p = subprocess.Popen(cmd, stdin=open(src, "rb") if src else subprocess.DEVNULL, stdout=open(dst, "wb") if dst else subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    _, status, ru = os.wait4(p.pid, 0)
    assert not status, cmd
    return ru.ru_utime + ru.ru_stime

same = lambda a, b: open(a, "rb").read() == open(b, "rb").read()
files = sorted(r["file"] for r in csv.DictReader(open("results/shapes.tsv"), delimiter="\t") if r["file"].startswith("test/"))
assert len(files) == 40
os.chdir(tempfile.mkdtemp(dir=os.path.dirname(os.path.abspath(__file__))))
for f in files[int(sys.argv[1])::int(sys.argv[2])]:
    p = D + f if os.path.exists(D + f) else D + "test/" + f.split("/")[-1]
    m = np.load(p, mmap_mode="r"); a = np.array(m[:max(12, PIX // m[0].size)])
    np.save("a.npy", a)
    (a.view(np.uint16) ^ 0x8000 if a.dtype == np.int16 else a).astype("<u2").tofile("a.raw")
    n, raw = f.split("/")[-1][:-4], ["-f", "rawvideo", "-pix_fmt", "gray16le", "-s", f"{a.shape[2]}x{a.shape[1]}"]
    t = cpu([B, "a.npy", "a.nbc"]), cpu([B, "-d", "a.nbc", "b.npy"])
    print(n, "ours", a.size, os.path.getsize("a.nbc"), *("%.3f" % x for x in t), same("a.npy", "b.npy"), flush=True)
    ff = ["ffmpeg", "-v", "error", "-threads", "1"]
    for e in "1", "3", "7":
        t = (cpu([*ff, *raw, "-r", "30", "-i", "-", "-c:v", "libjxl", "-distance", "0", "-effort", e, "-f", "image2pipe", "-"], "a.raw", "a.jxl"),
             cpu([*ff, "-f", "jpegxl_pipe", "-i", "-", "-fps_mode", "passthrough", *raw, "-"], "a.jxl", "b.raw"))
        print(n, "jxl" + e, a.size, os.path.getsize("a.jxl"), *("%.3f" % x for x in t), same("a.raw", "b.raw"), flush=True)
print("WORKER_DONE")
