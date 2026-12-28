"""download recordings from DANDI and Zenodo, values unchanged, and check them against the frozen checksums
recordings.tsv says for each one where it comes from, one frame kept in how many, and which plane of a volume
only the bytes of those frames are read, about a gigabyte of memory is enough
a file that is there already is not fetched again, only checked
the checksum decides, so a recording that changed in its archive is noticed
usage: fetch.py OUT [HALF [PATTERN]]   HALF is dev, test, validation or all, PATTERN is part of a name"""
import csv, hashlib, pathlib, shutil, sys, time, zipfile
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
HALVES = "dev", "test", "validation"


def recordings(half="all", pattern=""):
    assert half in (*HALVES, "all"), f"{half} is not one of {', '.join(HALVES)} or all"
    rows = list(csv.DictReader(open(HERE / "recordings.tsv"), delimiter="\t"))
    return [r for r in rows if half in (r["half"], "all") and pattern in r["name"]]


def checksums(half):
    return {name: sha for sha, name in (l.split() for l in open(HERE / half / "SHA256SUMS"))}


def movie(path, r):
    return np.lib.format.open_memmap(path, "w+", r["dtype"], tuple(int(r[k]) for k in ("frames", "height", "width")))


def dandi(r, path):
    import h5py, remfile
    m, every = movie(path, r), int(r["every"])
    n, H, W = m.shape
    axis, _, plane = r["plane"].partition(":")
    url = f"https://api.dandiarchive.org/api/assets/{r['asset']}/download/"
    # remfile keeps a gigabyte in memory when it is not told otherwise
    with h5py.File(remfile.File(url, _max_cache_size=60e6), "r") as f:
        d = f[r["series"]]
        # whole chunks, so that none is fetched twice, in bands of rows that fit in memory
        ct, cy = (d.chunks[0], d.chunks[2 if axis == "first" else 1]) if d.chunks else (64, H)
        last = (n - 1) * every + 1
        step = ct * max(1, 64 // ct)
        band = min(H, cy * max(1, int(48e6 // (min(step, last) * W * 2)) // cy))
        for t in range(0, last, step):
            for y in range(0, H, band):
                rows = slice(y, y + band)
                frames = slice(t, min(t + step, last))
                if axis == "first" and not d.chunks:
                    # one read of whole volumes is four times faster than a read for each plane
                    x = d[frames][:, int(plane), rows]
                else:
                    x = d[{"": (frames, rows), "first": (frames, int(plane or 0), rows), "last": (frames, rows, slice(None), int(plane or 0))}[axis]]
                x = x[-t % every::every]
                first = -(-t // every)
                m[first:first + len(x), rows] = x


def zenodo(r, path):
    import remfile, requests, tifffile
    tif = path.with_suffix(".tif")
    # Zenodo sometimes answers with an error, and a later try works
    for wait in 5, 10, 20, 40, None:
        try:
            # it leaves the length out of its answer to a plain request, so that is asked for by itself
            head = requests.head(r["asset"], timeout=60, allow_redirects=True)
            head.raise_for_status()
            # it can take 20 seconds for an answer, so it is asked for few and large pieces
            z = zipfile.ZipFile(remfile.File(r["asset"], size=int(head.headers["Content-Length"]), _min_chunk_size=8 << 20, _max_cache_size=50e6))
            break
        except Exception:
            if wait is None:
                raise
            time.sleep(wait)
    try:
        with z.open(r["path"]) as src, open(tif, "wb") as dst:
            shutil.copyfileobj(src, dst, 1 << 22)
        m = movie(path, r)
        with tifffile.TiffFile(tif) as t:
            for i in range(len(m)):
                m[i] = t.pages[i].asarray()
    finally:
        tif.unlink(missing_ok=True)


def main(out, half="all", pattern=""):
    rows, bad = recordings(half, pattern), []
    assert rows, f"no recording of {half} has {pattern!r} in its name"
    for r in rows:
        path = pathlib.Path(out, r["half"], r["name"] + ".npy")
        t = time.time()
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            part = path.with_suffix(".part")
            try:
                (zenodo if r["dataset"].startswith("zenodo") else dandi)(r, part)
            except Exception as e:
                # the others are still worth having
                print(path, f"NOT FETCHED: {e}", flush=True)
                bad.append(r["name"])
                continue
            part.rename(path)
        with open(path, "rb") as f:
            ok = hashlib.file_digest(f, "sha256").hexdigest() == checksums(r["half"])[r["name"] + ".npy"]
        print(path, "OK" if ok else "DIFFERS from the frozen checksum", f"{time.time() - t:.0f} s", flush=True)
        bad += [r["name"]] * (not ok)
    sys.exit(f"{len(bad)} of {len(rows)} differ or could not be fetched: {' '.join(bad)}" if bad else 0)


if __name__ == "__main__":
    if not 2 <= len(sys.argv) <= 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
