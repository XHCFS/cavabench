"""lossless baselines on frozen .npy recordings
one CSV row per file and codec
rows already in the CSV are skipped so a stopped run resumes
the input is the sample payload without the npy header
every row checks the round trip by SHA-256
zarr2_blosc uses typed samples. zarr2_blosc_bytes reproduces the historical byte input.
Use a fresh output CSV when changing the implementation.
usage: baselines.py OUT.csv CODEC[,CODEC...] FILE..."""
import csv, hashlib, os, resource, subprocess, sys, tempfile, time
import numpy as np
import numcodecs

CHUNK = 4 << 20  # bytes of whole frames per piece

CLI = {
    "gzip9": (["gzip", "-9", "-c"], ["gzip", "-dc"]),
    "zstd19": (["zstd", "-19", "-q", "-c"], ["zstd", "-dq", "-c"]),
    "zstd22long": (["zstd", "--ultra", "-22", "--long=27", "-q", "-c"], ["zstd", "-dq", "--long=27", "-c"]),
}
NUMCODECS = {
    "zarr2_blosc": numcodecs.Blosc("lz4", 5, numcodecs.Blosc.SHUFFLE),
    "zarr2_blosc_bytes": numcodecs.Blosc("lz4", 5, numcodecs.Blosc.SHUFFLE),
    "zarr3_zstd0": numcodecs.Zstd(0),
}

def frames(path, m):
    step = max(1, CHUNK // (m[0].nbytes))
    for t in range(0, m.shape[0], step):
        # a fresh map per piece so pages read earlier do not stay counted in this process's memory
        yield np.asarray(np.load(path, mmap_mode="r")[t:t + step])

# encoder options and decoder input options of the image codecs
# all of them run through ffmpeg on one thread
VIDEO = {
    "ffv1": (["-c:v", "ffv1", "-level", "3", "-context", "1", "-f", "nut"], []),
    "jxl": (["-c:v", "libjxl", "-distance", "0", "-effort", "7", "-f", "image2pipe"], ["-f", "jpegxl_pipe"]),
    "x265": (["-c:v", "libx265", "-x265-params", "lossless=1:pools=1:frame-threads=1:log-level=error", "-f", "nut"], []),
}

def video(m, codec, pix):
    _, h, w = m.shape
    raw = ["-f", "rawvideo", "-pix_fmt", pix, "-s", f"{w}x{h}"]
    ff, (enc, dec) = ["ffmpeg", "-v", "error", "-threads", "1"], VIDEO[codec]
    # passthrough keeps every decoded frame
    # the JPEG XL pipe reader can join frames into one packet and repeat their timestamps
    return [*ff, *raw, "-r", "30", "-i", "-", *enc, "-"], [*ff, *dec, "-i", "-", "-fps_mode", "passthrough", *raw, "-"]

def split12(lo, shift):
    """x265 lossless takes at most 12 bits
    the recording minimum lo is subtracted first
    when the rest still needs more than 12 bits its top 12 bits go to Y
    the bits below go to U and V stays zero
    returns the pixel format and the maps to and from the planes"""
    if not shift:
        return "gray12le", lambda a: a - lo, lambda d: d + lo
    def planes(a):
        u = a - lo
        return np.stack([u >> shift, u & ((1 << shift) - 1), np.zeros_like(u)], 1)
    return "yuv444p12le", planes, lambda d: (d[:, 0] << shift | d[:, 1]) + lo

def run(cmd, src, dst, feed, post=None, block=1 << 20):
    """stdin comes from the file src or from the pieces in feed
    stdout goes to the file dst or is hashed
    post maps each block of bytes back to samples before the hash
    returns seconds, peak MB of the child and the hash"""
    start = time.time()
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE if feed else src, stdout=subprocess.PIPE if dst is None else dst)
    sha = hashlib.sha256()
    if feed:
        for b in feed:
            p.stdin.write(b)
        p.stdin.close()
    else:
        for b in iter(lambda: p.stdout.read(block), b""):
            sha.update(post(b) if post else b)
    _, status, ru = os.wait4(p.pid, 0)
    if status:
        sys.exit(f"{cmd[0]} failed with status {status}")
    return time.time() - start, ru.ru_maxrss // 1024, sha.hexdigest()

def measure(path, codec):
    m = np.load(path, mmap_mode="r")
    # counts in 8 bits go to every codec as 8 bits, all others as 16
    out, pix = ("u1", "gray") if m.dtype == np.uint8 else ("<u2", "gray16le")
    # int16 goes to the image codecs with its sign bit flipped so values near zero stay near 32768
    flip = m.dtype == np.int16 and codec in VIDEO
    plain = lambda: ((np.asarray(a).view(np.uint16) ^ 0x8000 if flip else a).astype(out, copy=False) for a in frames(path, m))
    pieces = lambda: (a.tobytes() for a in plain())
    want = hashlib.sha256()
    for b in pieces():
        want.update(b)
    post, block = None, 1 << 20
    if codec == "x265":
        ends = [(int(a.min()), int(a.max())) for a in plain()]
        lo, hi = min(e[0] for e in ends), max(e[1] for e in ends)
        shift = max(0, (hi - lo).bit_length() - 12)
        pix, fwd, inv = split12(lo, shift)
        pieces = lambda: (fwd(a).astype("<u2", copy=False).tobytes() for a in plain())
        shape = (-1, 3, *m.shape[1:]) if shift else (-1, *m.shape[1:])
        block = int(np.prod(shape[1:])) * 2 * max(1, CHUNK // m[0].nbytes)
        post = lambda b: inv(np.frombuffer(b, "<u2").reshape(shape)).astype(out).tobytes()
    if codec in NUMCODECS:
        c, size, enc, dec, sha = NUMCODECS[codec], 0, 0.0, 0.0, hashlib.sha256()
        # Blosc infers the shuffle element size from the buffer format.
        chunks = (np.ascontiguousarray(a) for a in plain()) if codec == "zarr2_blosc" else pieces()
        for b in chunks:
            t = time.time(); z = c.encode(b); enc += time.time() - t
            if codec == "zarr2_blosc" and z[3] != b.itemsize:
                raise ValueError(f"{path}: wrong element size in Blosc header")
            t = time.time(); d = c.decode(z); dec += time.time() - t
            sha.update(d)
            size += len(z)
        # process high-water mark: an upper bound for this codec
        peak, sha = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024, sha.hexdigest()
    else:
        enc_cmd, dec_cmd = video(m, codec, pix) if codec in VIDEO else CLI[codec]
        with tempfile.TemporaryFile(dir=os.path.dirname(os.path.abspath(sys.argv[1]))) as f:
            enc, p1, _ = run(enc_cmd, None, f, pieces())
            size = f.tell()
            f.seek(0)
            dec, p2, sha = run(dec_cmd, f, None, None, post, block)
        peak = max(p1, p2)
    return m.nbytes, size, enc, dec, peak, sha == want.hexdigest()

def main():
    out, codecs, files = sys.argv[1], sys.argv[2].split(","), sys.argv[3:]
    fresh = not os.path.exists(out) or os.path.getsize(out) == 0
    done = set() if fresh else {(r["file"], r["codec"]) for r in csv.DictReader(open(out))}
    cols = ["file", "codec", "raw_bytes", "comp_bytes", "ratio", "enc_s", "dec_s", "peak_mb", "roundtrip_ok"]
    with open(out, "a", newline="") as f:
        w = csv.writer(f)
        if fresh:
            w.writerow(cols)
        for codec in codecs:
            for path in files:
                if (path, codec) in done:
                    continue
                raw, size, enc, dec, peak, ok = measure(path, codec)
                w.writerow([path, codec, raw, size, f"{raw / size:.4f}", f"{enc:.2f}", f"{dec:.2f}", peak, ok])
                f.flush()
                print(path, codec, f"{raw / size:.3f}", f"{enc:.1f}s", f"{dec:.1f}s", f"{peak}MB", ok, flush=True)

if __name__ == "__main__":
    main()
