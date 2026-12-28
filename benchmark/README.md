# The recordings

67 recordings of 21 public data sets. Nothing is stored here, `make fetch HALF=... DATA=...` downloads them and checks every one against `SHA256SUMS` of its half.

| Half | Recordings | Use |
|---|---|---|
| `test` | 40 of 7 labs, 5.6 GB | never for tuning, a design runs on them once |
| `dev` | 8 of 5 labs, 1.4 GB | tuning |
| `validation` | 19 of 9 more labs and one of `dev`, 3.7 GB | tuning, they chose the second store of the paper |

`recordings.tsv` has a line for each: the archive's data set, version and file, the series in it, one frame kept in `every`, the plane of a volume with the axis it lies on, the shape, and the frame rate `fs` and decay time `tau` that Suite2p and CaImAn get. Values are as published, in 16 bits, with whole frames and from the first frame on. The frame rate is the one that is left after frames were dropped.

## Data sets

The entries are in `datasets.bib`, with the paper that the archive names. Please cite both when you use a recording.

| Data set | Entry | Licence | Tuning | Test | Validation | Paper |
|---|---|---|---:|---:|---:|---|
| [Simultaneous loose seal cell-attached recordings and two-photon imaging of GCaMP8 expressing mouse V1 neurons with drifting gratings visual stimuli](https://dandiarchive.org/dandiset/000168/draft) | `dandi000168` | CC-BY-4.0 |  | 10 |  | [`zhang2021`](https://doi.org/10.1101/2021.11.08.467793) |
| [Inferring monosynaptic connections from paired spine calcium imaging and large-scale recording of extracellular spiking](https://doi.org/10.48324/dandi.000223/0.260528.0906) | `dandi000223` | CC-BY-4.0 |  |  | 1 | [`xue2022`](https://doi.org/10.1088/1741-2552/ac8765) |
| [Innate and plastic mechanisms for maternal behaviour in auditory cortex](https://doi.org/10.48324/dandi.000249/0.230423.1416) | `dandi000249` | CC-BY-4.0 |  |  | 2 | [`schiavo2020`](https://doi.org/10.1038/s41586-020-2807-6) |
| [Two-photon calcium imaging of EPG cells in Drosophila Melanogaster presented with cues of varying reliability](https://doi.org/10.48324/dandi.000289/0.240801.1040) | `dandi000289` | CC-BY-4.0 |  |  | 2 | none named |
| [Multiphoton imaging in macaque visual cortex (preliminary data)](https://dandiarchive.org/dandiset/000347/draft) | `dandi000347` | CC-BY-4.0 | 1 |  | 2 | none named |
| [MICrONS Two Photon Functional Imaging](https://doi.org/10.48324/dandi.000402/0.230307.2132) | `dandi000402` | CC-BY-4.0 |  |  | 1 | [`microns2021`](https://doi.org/10.1101/2021.07.28.454025) |
| [Guide to the construction and use of an adaptive optics two-photon microscope with direct wavefront sensing](https://doi.org/10.48324/dandi.000454/0.230302.2331) | `dandi000454` | CC0-1.0 |  | 2 |  | none named |
| [ASAP4 data](https://dandiarchive.org/dandiset/000566/draft) | `dandi000566` | CC-BY-4.0 | 1 |  |  | [`evans2023`](https://doi.org/10.1038/s41592-023-01913-z) |
| [Molecularly Identified CA1 Interneuron Dynamics](https://doi.org/10.48324/dandi.000625/0.231114.0019) | `dandi000625` | CC-BY-4.0 | 3 |  |  | [`geiller2020`](https://doi.org/10.1016/j.neuron.2020.09.013) |
| [An optical design enabling lightweight and large field-of-view head-mounted microscopes](https://doi.org/10.48324/dandi.000691/0.260827.1358) | `dandi000691` | CC-BY-4.0 |  |  | 1 | [`scherrer2023`](https://doi.org/10.1038/s41592-023-01806-1) |
| [Mapping the Neural Dynamics of Locomotion across the Drosophila Brain](https://doi.org/10.48324/dandi.000727/0.240106.0043) | `dandi000727` | CC-BY-4.0 |  | 9 |  | [`brezovec2022`](https://doi.org/10.1101/2022.03.20.485047) |
| [Allen Institute - Visual Coding - Optical Physiology](https://doi.org/10.48324/dandi.000728/0.240827.1809) | `dandi000728` | CC-BY-4.0 | 1 |  |  | none named |
| [Dataset for Mapping model units to visual neurons reveals population code for social behavior](https://doi.org/10.48324/dandi.000951/0.240418.2218) | `dandi000951` | CC-BY-4.0 |  |  | 2 | [`cowley2024`](https://doi.org/10.1038/s41586-024-07451-8) |
| [Mesoscale Two-Photon Calcium Imaging of Population Level Odor Responses from the Mouse Olfactory Bulb](https://doi.org/10.48324/dandi.001170/0.260528.1016) | `dandi001170` | CC-BY-4.0 |  |  | 2 | [`ling2023`](https://doi.org/10.1101/2023.04.24.538157) |
| [Aging-associated decrease of PGC-1α promotes pain chronification](https://dandiarchive.org/dandiset/001430/draft) | `dandi001430` | CC-BY-4.0 | 2 |  |  | none named |
| [1R01NS138075-01](https://doi.org/10.48324/dandi.001462/0.250602.1536) | `dandi001462` | CC-BY-4.0 |  |  | 2 | none named |
| [In-vivo Cortical Recording for eBRIC](https://doi.org/10.48324/dandi.001559/0.250902.2058) | `dandi001559` | CC-BY-4.0 |  | 2 |  | [`tian2025`](https://doi.org/10.1021/acssensors.5c01093) |
| [Preliminary two-photon calcium imaging data for 1R01NS136988-01: The functional role and neural basis of rapid turns in olfactory search behavior](https://doi.org/10.48324/dandi.001565/0.250901.0248) | `dandi001565` | CC-BY-4.0 |  | 10 |  | none named |
| [1R01NS138075-02](https://doi.org/10.48324/dandi.001861/0.260609.1800) | `dandi001861` | CC-BY-4.0 |  |  | 2 | none named |
| [Theint et al. 2026 V1 a-syn Imaging](https://dandiarchive.org/dandiset/002021/draft) | `dandi002021` | CC-BY-4.0 |  |  | 2 | [`theint2025`](https://doi.org/10.1101/2025.07.31.668024) |
| [Statistically unbiased prediction enables accurate denoising of voltage imaging data](https://doi.org/10.5281/zenodo.8176722) | `zenodo8176722` | CC-BY-4.0 |  | 7 |  | [`support`](https://doi.org/10.1038/s41592-023-02005-8) |

Data sets without a version number are drafts in the archive and can change. A failed checksum shows it.

## Programs

- `fetch.py` downloads and checks, `settings.py` lists settings.
- `baselines.py` and `lossy_refs.py` measure the codecs of today. They need gzip, zstd 1.5.7 and an FFmpeg with libx265 and libjxl. The paper's sizes are from FFmpeg 7.1, x265 4.1 and libjxl 0.11.
- `add_codec.sh` and `run_codec.py` measure a new codec, `leaderboard.py` makes the table.
- `noise.py` fits gain and dark level, `test_benchmark.py` tests what needs no recording.
