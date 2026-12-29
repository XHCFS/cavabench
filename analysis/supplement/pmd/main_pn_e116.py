import base64, glob, io, os, queue, subprocess, sys, tarfile, threading, time
START = time.time()
# JOBS are (recording, program, arguments) in the order they start, one for each card at a time
JOBS, SEED, HOURS = %r, %r, %r
W = "/kaggle/working"
now = lambda: time.strftime("%%FT%%TZ", time.gmtime())
find = lambda n: glob.glob("/kaggle/input/**/" + n, recursive=True)
print("start", now(), flush=True)
subprocess.run("nvidia-smi -L; nproc; free -g | head -2; df -h /tmp | tail -1", shell=True)
tarfile.open(fileobj=io.BytesIO(base64.b64decode(%r))).extractall("/tmp/pn", filter="data")
tarfile.open(find("env.bin")[0]).extractall("/tmp", filter="fully_trusted")
subprocess.run(["bash", "-c", r"""
set -ex
pip install -q uv==0.14.0
# with it uv installs into the image's own python
unset UV_SYSTEM_PYTHON UV_PIP_SYSTEM_PYTHON
export UV_PYTHON_INSTALL_DIR=/tmp/uvpy
uv venv -q --python 3.13 /tmp/nv
export UV_PYTHON=/tmp/nv/bin/python
# the versions Necoda's README and requirements name, without the parts for TensorRT and NWB
uv pip install -q torch==2.6.0 torchvision==0.21.0 --index-url https://download.pytorch.org/whl/cu124
uv pip install -q numpy==2.4.4 compressai==1.2.6 einops==0.8.2 pytorch-msssim==1.0.0 PyYAML==6.0.3 tifffile==2026.5.2 tqdm==4.67.3
uv pip install -q lazy_loader pytorch-lightning h5py scipy networkx psutil scikit-image tensorboard cvxpy opencv-python-headless imagecodecs
uv pip install -q --no-deps git+https://github.com/fastophys/fastophys@55e4ceb
git clone -q https://github.com/TSuXinH/Necoda /tmp/Necoda
git -C /tmp/Necoda checkout -q b943fc4
git -C /tmp/Necoda log -1 --format=%%H
uv pip freeze > /kaggle/working/freeze.txt
/tmp/nv/bin/python -c "import torch, compressai, fastophys.compression; print(torch.__version__, torch.cuda.device_count(), compressai.__version__)"
"""], check=True)
env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "PYTHONHOME", "MPLBACKEND")}
# memory the allocator holds in pieces can be used, the numbers stay the same
env["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"
lock, ready = threading.Lock(), {}


def halves(n):
    # A1 with the numpy of the analysis kernels, so that its hash is theirs
    with lock:
        if n not in ready:
            d = f"{W}/{n}.dec"
            os.makedirs(d, exist_ok=True); os.makedirs(f"/tmp/a/{n}", exist_ok=True)
            subprocess.run(["/tmp/env/py/bin/python3.13", "/tmp/pn/twin_noise.py", find(n + ".npy")[0], f"/tmp/a/{n}/A1.npy", SEED, "0"], check=True, env=env)
            ready[n] = subprocess.run(["sha256sum", "A1.npy"], cwd=f"/tmp/a/{n}", capture_output=True, text=True, check=True).stdout
            open(d + "/A1.sha256", "w").write(ready[n])
    return f"/tmp/a/{n}/A1.npy", f"{W}/{n}.dec"


# a job leaves this list when its movies are written
left, jobs = list(JOBS), queue.Queue()
for j in JOBS:
    jobs.put(j)


def run(i, n, prog, *args):
    a, d = halves(n)
    t = time.time()
    # a session ends after 12 hours and keeps nothing, so the last job is cut off before
    r = subprocess.run(["timeout", str(int(START + 11.5 * 3600 - t)), "/tmp/nv/bin/python", f"/tmp/pn/{prog}.py", a, d, *args], env={**env, "CUDA_VISIBLE_DEVICES": str(i)}, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    tag = args[0] if args else "pmd"
    open(f"{d}/{tag}.log", "w").write(r.stdout)
    print(now(), "card", i, n, prog, *args, "rc", r.returncode, "s", round(time.time() - t), "\n   " + "\n   ".join(r.stdout.strip().splitlines()[-(12 if r.returncode else 2):]), flush=True)
    # the text comes after its movie, so a finished one is kept when the program fails later
    # the other card may be writing its movie of the same recording
    for x in glob.glob(f"{d}/{'N3?' if prog == 'pmd' else args[0]}.txt"):
        subprocess.run(["/tmp/env/bin/zstd", "-q", "-9", "-T2", "--rm", "-f", x[:-3] + "npy"], check=True)
        print("   " + os.path.basename(x), open(x).read().split("\n")[1], flush=True)
    return r.returncode == 0


def card(i):
    while True:
        try:
            job = jobs.get_nowait()
        except queue.Empty:
            return
        if time.time() - START > HOURS * 3600:
            print(now(), "no time left for", *job, flush=True)
            continue
        try:
            if run(i, *job):
                left.remove(job)
        except Exception as e:
            print(now(), "failed", *job, repr(e), flush=True)


cards = [threading.Thread(target=card, args=(i,)) for i in range(int(subprocess.run("nvidia-smi -L | wc -l", shell=True, capture_output=True, text=True).stdout))]
for c in cards:
    c.start()
for c in cards:
    c.join()
print("PN_DONE failed", left, "end", now(), flush=True)
sys.exit(bool(left))
