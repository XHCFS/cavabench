"""runs PMD and Necoda on a private Kaggle GPU kernel, the decoded movies stay there as its output for the analysis kernels
JOBS.txt has lines `RECORDING PROGRAM ARGUMENTS`, PROGRAM is pmd or necoda, the first argument of necoda is the name of its movie
usage: KAGGLE_CONFIG_DIR=/home/lab/.kaggle push_pn.py KERNEL DATASET,... JOBS.txt SEED HOURS"""
import base64, io, json, os, sys, tarfile, tempfile
sys.path.insert(0, "/home/lab/work/tools")
sys.dont_write_bytecode = True
import kag

name, data, jobs, seed, hours = sys.argv[1:]
here = os.path.dirname(os.path.abspath(__file__))
assert name.startswith("lab96-") and all(d.startswith("lab96-") for d in data.split(",")), __doc__
kag.USER = json.load(open(os.environ["KAGGLE_CONFIG_DIR"] + "/kaggle.json"))["username"]
rows = [tuple(l.split()) for l in open(jobs) if l.strip()]
assert rows and all(r[1] == "pmd" and len(r) == 2 or r[1] == "necoda" and len(r) >= 4 and r[2].startswith("N") for r in rows)
b = io.BytesIO()
with tarfile.open(fileobj=b, mode="w:gz") as a:
    for f in "pmd.py", "necoda.py":
        a.add(f"{here}/{f}", f)
    for f in "twin_noise.py", "local_noise.py", "noise_fit.py":
        a.add(f"/home/lab/tmp/e111/pl/{f}", f)
with tempfile.TemporaryDirectory() as d:
    code = open(here + "/main_pn.py").read() % (rows, seed, float(hours), base64.b64encode(b.getvalue()).decode())
    compile(code, "main.py", "exec")
    open(d + "/main.py", "w").write(code)
    json.dump({"id": f"{kag.USER}/{name}", "title": name, "code_file": "main.py", "language": "python", "kernel_type": "script",
               "is_private": True, "enable_gpu": True, "enable_tpu": False, "enable_internet": True, "dataset_sources": [f"{kag.USER}/{x}" for x in data.split(",")],
               "kernel_sources": [f"{kag.USER}/lab96-env"], "competition_sources": [], "model_sources": []}, open(d + "/kernel-metadata.json", "w"))
    rc, out = kag.kaggle("kernels", "push", "-p", d, "--accelerator", "NvidiaTeslaT4")
print(out[-300:])
sys.exit(rc or "successfully pushed" not in out or "not valid" in out)
