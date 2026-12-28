# make figures    every figure and table from the result tables in this repository
# make analyses   Suite2p and CaImAn on downloaded recordings, beside the published values
# make look       the one run on the 40 test recordings from end to end
# make paper      the figures and the PDF
# README.md gives the time and the disk each of them takes
include NAMES

PY = python3
# the python that has CaImAn, empty leaves CaImAn out of make analyses
CM_PY =
# where recordings and runs go, about 10 GB of recordings in all
DATA = data
RUNS = runs
# dev, test or validation, and part of a name to take only some of its recordings
HALF = validation
ONLY =

# the program under test, any clone of its repository that has the six frozen source files
TOOL_URL = https://github.com/$(OWNER)/$(TOOL)
TOOL_VERSION = v0.1.0

R = results
FIGS = paper/figs
TEX = tectonic -X compile

all: figures

# --- from the tables in this repository

FIGURES = benchmark ratios disagree fair_first fair_second fair_choice size

# every figure by itself, so that make -j draws several at a time
# its test compares the numbers in the figure with the files it is drawn from
# the test comes first, so that a wrong figure never takes the place of a good one
figures: $(FIGURES:%=figure-%) tables

figure-%: SCRIPT = $*
figure-fair_%: SCRIPT = fair
figure-benchmark: READS = $R/shapes.tsv
figure-benchmark: TEST_READS = $R/baselines.csv $R/shapes.tsv
figure-ratios: READS = $R/baselines.csv $R/first/r_full.tsv $R/first/m.tsv $R/look/r_N20.tsv $R/look/m_N20.tsv
figure-disagree: READS = $R/first/m.tsv $R/first/clipped_halves.txt
figure-fair_first: READS = $R/first/m.tsv
figure-fair_second: READS = $R/look/m_N20.tsv
figure-fair_choice: READS = $R/choice/m_N20.tsv
figure-size: READS = $R/choice
TEST_READS = $(READS)

$(FIGURES:%=figure-%): figure-%:
	mkdir -p $(FIGS)
	$(PY) figures/test_$(SCRIPT).py $(TEST_READS)
	$(PY) figures/$(SCRIPT).py $(FIGS)/$* $(READS)

tables:
	$(PY) figures/test_tables.py $R paper/main.tex
	$(PY) figures/tables.py $R > $R/tables.tex

# the PDF, paper/figs/example.pdf is drawn from movies and comes with the repository
paper: figures
	cd paper && $(TEX) main.tex

leaderboard:
	$(PY) benchmark/leaderboard.py README.md

banner:
	$(PY) assets/banner.py $R/look

# what needs no recording and no network
check: frozen
	$(PY) benchmark/test_benchmark.py
	$(PY) benchmark/leaderboard.py README.md --check
	$(MAKE) figures FIGS=$(or $(TMPDIR),/tmp)/$(BENCH)-figures

# the scripts and sources of the one run have the hashes written down before it
frozen:
	grep ' analysis/' rules/frozen.sha256 | grep -v /nbl$$ | sha256sum --quiet -c

# --- on recordings

fetch:
	$(PY) benchmark/fetch.py $(DATA) $(HALF) $(ONLY)

# two environments, because Suite2p and CaImAn ask for other versions of the same packages
env:
	python3 -m venv .venv/suite2p && .venv/suite2p/bin/pip install -r environment/suite2p.txt -c environment/suite2p.lock.txt
	python3 -m venv .venv/caiman && .venv/caiman/bin/pip install -r environment/caiman.txt
	@echo "now: make analyses PY=$(CURDIR)/.venv/suite2p/bin/python CM_PY=$(CURDIR)/.venv/caiman/bin/python"

# clones the tool, takes its frozen sources and builds the program of the one run
tool: analysis/nbl
analysis/nbl: rules/frozen.sha256
	rm -rf tool && mkdir tool
	git clone -q $(TOOL_URL) tool/clone && git -C tool/clone checkout -q $(TOOL_VERSION)
	for f in nbc.c nbl.c nbl.h nbc.h rans.h nbc_cli.c; do find tool/clone -name $$f -exec cp {} tool/ \; ; done
	grep ' tool/' rules/frozen.sha256 | sha256sum --quiet -c
	$(CC) -O3 -static -ffp-contract=off -o $@ tool/nbc_cli.c tool/nbc.c tool/nbl.c -lm
	grep ' $@$$' rules/frozen.sha256 | sha256sum --quiet -c || echo "another compiler than the lab's, so another file, the hashes of the movies decide"

# the validation recordings ran at 20, 40 and 80 times with the seeds 11 and 12, the test recordings at 20 and 40 with 21 and 22
PUBLISHED = $(if $(filter test,$(HALF)),look,choice)
analyses: export RUNGS = $(if $(filter test,$(HALF)),20 40,20 40 80)
analyses: export SEEDS = $(if $(filter test,$(HALF)),21 22,11 12)
analyses: export PY := $(PY)
analyses: export CM_PY := $(CM_PY)
analyses: frozen analysis/nbl fetch
	analysis/run.sh $(DATA) $(HALF) $(RUNS)/$(HALF) $(ONLY)
	$(PY) analysis/compare.py $(RUNS)/$(HALF) $R/$(PUBLISHED) $(RUNGS)

look: HALF = test
look: ONLY =
look: export PY := $(PY)
look: export CM_PY := $(CM_PY)
look: frozen analysis/nbl fetch
	analysis/look.sh $(DATA) $(RUNS)/look

# the lossless baselines and the two Anscombe codecs, sizes and speeds of this machine
baselines: HALF = all
baselines: fetch
	mkdir -p $(RUNS)
	$(PY) benchmark/baselines.py $(RUNS)/baselines.csv zarr2_blosc,zarr3_zstd0,ffv1,gzip9,zstd19,zstd22long,x265,jxl `find $(DATA)/dev $(DATA)/test -name '*.npy' | sort`
	$(PY) benchmark/lossy_refs.py $(RUNS)/lossy_refs.csv anscombe_blosc,atlab_diff_zstd `find $(DATA)/dev $(DATA)/test -name '*.npy' | sort`

# gain and dark level of every recording
noise: HALF = all
noise: fetch
	mkdir -p $(RUNS)
	$(PY) benchmark/noise.py $(DATA) $(RUNS)/noise_fit.tsv $R/noise_fit.tsv

# the figure with one frame and one cell, from the movies of one validation recording
EXAMPLE = d000402_17797_k3
figure-example: export PY := $(PY)
figure-example: HALF = validation
figure-example: ONLY = $(EXAMPLE)
figure-example: frozen analysis/nbl fetch
	analysis/example.sh $(DATA)/validation/$(EXAMPLE).npy $(RUNS)/example
	$(PY) figures/test_example.py $(RUNS)/example N20 2.1005
	$(PY) figures/example.py $(FIGS)/example $(RUNS)/example N20 2.1005

.PHONY: all figures tables paper leaderboard banner check frozen fetch env tool analyses look baselines noise $(FIGURES:%=figure-%) figure-example
