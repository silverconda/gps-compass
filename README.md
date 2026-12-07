# GPS L1 compass: heading accuracy with four-point-fed patch and choke-ring antennas

This project investigates whether **four-point-fed patch antennas** and **choke-ring ground planes** can improve the heading measured by a two-antenna GPS L1 compass. Each end of the baseline has a patch. Four feed points on a patch excite the desired circular polarization. The compass estimates the direction from the rear antenna to the front antenna using carrier-phase measurements.

It covers four research topics:

1. **Heading accuracy improvement** of an L1 GPS compass using four-point-fed patch antennas and choke-ring antennas
2. **Theoretical analysis of phase-center stability** of a GPS patch antenna
3. **Impact of antenna PCO and PCV** on the heading accuracy of a GPS compass
4. **Choke-ring antenna design** for multipath suppression in a GPS compass

Everything is in this repository. Reading the documents and exploring the saved results needs no installation at all. Re-running the simulations needs only the bundled offline Python kit, with no internet connection. Building the antenna models needs a licensed CST Studio Suite 2024.

## Repository layout

```
docs/
  01-compass-heading/        Volume 1  Compass-heading        .docx .pdf .md
  02-patch-phase-center/     Volume 2  Patch-phase-center     .docx .pdf .md
  03-pco-pcv-heading/        Volume 3  PCO-PCV-heading        .docx .pdf .md
  04-choke-ring-design/      Volume 4  Choke-ring-design      .docx .pdf .md
  handbook/                  Integrated handbook + 10-page overview essay (.docx .pdf .md)
  references/                Source publications: 1 original, 2 substitutes (see its README)
simulation/
  results-atlas/             Computed results: Explore.html, Results-Atlas.pdf, data, figures, code
  cst-builder/               CST Studio Suite 2024 models, builder, field-processing and handbook analysis
offline-python/
  python-3.14/               Python 3.14.10 installer + 22 locked wheels (runs every simulation)
  python-3.4-legacy/         Optional Python 3.4.4 kit (demo only)
```

## Start here (no installation)

| I want to… | Open |
|---|---|
| See the numerical results interactively | `simulation/results-atlas/Explore.html` (works offline in any browser) |
| Read the results as a report | `simulation/results-atlas/Results-Atlas.pdf` (30 pages) |
| Understand the theory for one topic | the volume PDF in `docs/0x-…/` (table below) |
| Get the big picture in 10 pages | `docs/handbook/GPS-L1-Compass-overview.pdf` |
| Build the antennas in CST | `simulation/cst-builder/START-HERE.md` |

## The documents

Each topic has the same content in three formats: **.docx** is the editable source, **.pdf** is for reading and printing, and **.md** is self-contained Markdown with embedded figures. Page counts refer to the PDFs.

| Volume | Topic | File stem | Pages | Question it follows |
|---|---|---|---:|---|
| 1 | Heading accuracy | `docs/01-compass-heading/Compass-heading` | 128 | How do feed symmetry, reflected signals, baseline length and satellite geometry affect heading? |
| 2 | Phase-center stability | `docs/02-patch-phase-center/Patch-phase-center` | 119 | How do you fit a phase center to a complex angular field, then adjust the feeds? Start with section 2 for the feed-phase derivative. |
| 3 | PCO & PCV impact | `docs/03-pco-pcv-heading/PCO-PCV-heading` | 134 | Which calibration errors cancel between antennas, and which bias the heading? Section 2 explains how a bias can pass a residual check. |
| 4 | Choke-ring design | `docs/04-choke-ring-design/Choke-ring-design` | 121 | How do groove dimensions affect fields, and what measurements connect that result to multipath suppression? |
| — | All four, integrated | `docs/handbook/L1-Compass-Handbook` | 101 | The original handbook the volumes were split from. Part III, the phase-stability and heading derivations, starts on **page 20**. Part V, laboratory and field practice, starts on **page 65**, and its CST 2024 workspace setup is on page 66. |
| — | Overview essay | `docs/handbook/GPS-L1-Compass-overview` | 10 | From a four-point-fed patch and choke rings to a true-north heading. |

The Volume 2 PDF and the overview's PDF and Markdown were generated from their Word files. The other PDFs came with the project, so their typography differs slightly.

### Source publications

| Topic | Original | In this repository |
|---|---|---|
| N-point feed patch | Lennen, Hand & Westfall (1996), US 5,515,057 | **Original** patent PDF |
| Phase & group delay of CP GPS patches | Dong, Williams, Jackson & Basilio (2007), ION AM | **Substitute:** Pozar & Duffy (1997), dual-band CP stacked patch for GPS |
| Choke-ring ground plane | Tranquilla, Carr & Al-Rizzo (1994), IEEE TAP 42(7) | **Substitute:** Tripathi, Elmarissi & Caizzone (2025), vertical choke rings |

The 2007 and 1994 originals are not freely available. The substitutes are different papers on the same subject. [`docs/references/README.md`](docs/references/README.md) gives full citations, links to the originals and which sections of each substitute to read.

## How the antenna measurement reaches the heading estimate

The **antenna reference point** is a mechanical point you can survey. The **phase-center offset (PCO)** is the displacement from that point to a fitted electrical center. **Phase-center variation (PCV)** is the direction-dependent path error left after fitting that center. At L1, one carrier cycle corresponds to about 190.3 mm of path. One degree of carrier phase therefore corresponds to approximately 0.529 mm.

For a small differential transverse displacement, the heading change in radians is approximately the displacement divided by the horizontal baseline length. For example, moving only the front electrical center 3 mm east on a level, north-facing 1 m baseline produces an apparent heading shift of about 0.172°. Moving both centers east by the same amount preserves their separation. For PCV, each satellite samples a different part of each antenna's map, so the full heading calculation also needs the relative antenna orientations and the satellite geometry.

## Exploring the computed results

In `Explore.html`, select **Over water**, a **1 m** baseline, **0°** pitch, a **10°** elevation mask, **3 mm** differential PCO and **uncorrected** calibration. Raising the assumed ground-echo rejection from **0 dB to 12 dB** reduces the modeled RMS heading error from **0.3415° to 0.2095°**. Keeping 12 dB and applying exact correction of the imposed PCO and PCV gives **0.1281°**. Switch to the mast scene to see how little ground-only rejection helps when a local reflector dominates.

| Question | Where to inspect the answer |
|---|---|
| How much do heading error and solution availability change together? | Atlas PDF pp. 3–12, `data/heading-cases.csv` and `data/paired-intervals.csv` |
| Which feed errors change the fitted center or residual map? | pp. 13–18, `data/feed-maps.csv` and `data/feed-tolerances.csv.gz` |
| Does groove depth increase or decrease the upper/lower field contrast? | pp. 19–23, `data/wave-runs.csv` and `figures/wave-cycle.gif` |
| How do satellite motion, material, antenna height and roughness affect the result? | pp. 25–30 and the orbital and surface-response data in `data/` |

The heading study evaluates **3,888 configurations against the same 384 synthetic skies**. Of 1,492,992 case–sky evaluations, 1,282,824 passed the geometry screen. Account for the repeated skies when interpreting uncertainty. The 12 dB ground rejection is an **assumption** in the heading model. The separate 2D field solver measures upper/lower field contrast on a finite arc, and that value cannot be inserted directly as the rejection of a complete 3D antenna. See `simulation/results-atlas/METHODS.md` for equations, units, masks and seeds.

## Running the simulations offline (Windows x64)

### 1. One-time setup (no internet needed)

1. Run `offline-python\python-3.14\python-3.14.10-amd64.exe` with the default options (skip it if a regular 64-bit CPython 3.14 is installed).
2. Run `offline-python\python-3.14\install-offline.cmd`. If several Pythons are installed, pass the path: `install-offline.cmd "C:\path\to\python.exe"`. It creates `.venv`, installs the 22 local wheels with hash checking, runs `pip check` and a smoke test.

Details and the package list are in [`offline-python/README.md`](offline-python/README.md).

### 2. Run (Command Prompt, from the repository root)

```bat
set "L1PY=%CD%\offline-python\python-3.14\.venv\Scripts\python.exe"
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
```

**Results atlas.** These scripts regenerate everything in `simulation/results-atlas` (data, figures, PDF, Explore.html). Run them in order and stop at the first error.

```bat
cd simulation\results-atlas
"%L1PY%" code\view_results.py
"%L1PY%" code\navigation.py
"%L1PY%" code\statistics.py
"%L1PY%" code\hardware.py
"%L1PY%" code\reflections.py
"%L1PY%" code\orbits.py
"%L1PY%" code\waves.py
"%L1PY%" code\control.py
"%L1PY%" code\atlas.py
"%L1PY%" code\visuals.py
"%L1PY%" code\explorer.py
cd ..\..
```

`view_results.py` only opens the desktop viewer; close it to continue. The scripts overwrite the committed outputs. To return to them afterwards, run `git checkout -- simulation/results-atlas`. `Reproduce.md` shows how to recover the over-water **0.2095°** result from the saved per-epoch array.

**Handbook studies and the CST field pipeline.**

```bat
cd simulation\cst-builder
"%L1PY%" examples\test_pipeline.py
"%L1PY%" analysis\reproduce_handbook.py
```

`test_pipeline.py` checks the export processor and heading mapping against independent fixtures (known translation, delay, cancellation). `reproduce_handbook.py` regenerates every handbook plate into `analysis/data` and `analysis/figures`.

### Verified offline

On Windows 11 x64 the bundled Python 3.14.10 and wheels were installed with no package index (`--no-index`, hash-checked). `pip check` and the smoke test passed, and every script above ran successfully. The full atlas takes about a minute, most of it in `waves.py`. Every regenerated table and array matched the committed results to floating-point rounding (largest absolute difference 1.6×10⁻⁹), and the 0.2095° headline value reproduced exactly. The legacy Python 3.4 kit was also installed offline and its demo ran.

## Building and testing the CST models

On a Windows computer with licensed desktop CST Studio Suite 2024, run `simulation\cst-builder\Build-Projects.cmd`. It generates six editable native projects in a timestamped folder (ignored by git). The supplied assets are model definitions. Native generation and solving still need to be verified in CST. If COM automation is unavailable, follow the manual macro route in `simulation/cst-builder/START-HERE.md`.

| Models | Comparison |
|---|---|
| `B_quad_flat` and `D_quad_choke` | First comparison. Hold the four-feed patch fixed and change the ground plane. |
| `A_dual_flat` and `C_dual_choke` | Two-feed controls for distinguishing feed and ground-plane effects. |
| `Pair_flat` and `Pair_choke` | Two four-feed units on a 1 m baseline. Add the actual deck, enclosure or local scatterers when investigating installation effects. |

`models/starters/` holds the handbook's two simpler starter macros (`Build_Flat.bas`, `Build_Choke.bas`), which `analysis/code/write_starters.py` regenerates.

Start with the flat four-feed model at **1.57542 GHz**. Verify port polarity, geometry and mesh convergence. Solve individual ports with the others matched, then combine their complex fields in quadrature. Check sky-side right-hand circular polarization. Keep the angular grid, reference origin, power normalization and frequency samples the same between flat and grooved cases. Export the complex fields and full S-matrix. `START-HERE.md` documents the CSV columns and how to use `analysis/active_match.py`, `analysis/antenna_fields.py` and `analysis/heading_from_maps.py`.

A hardware heading claim requires two installed antenna responses and an independent heading reference. Compare field residuals against a surveyed baseline over matched sessions, and record both heading error and solution availability.

## Scope of the evidence

No CST runs, VNA or chamber measurements, or surveyed receiver observations are included. The results come from analytical models, a 2D field solver and synthetic skies, and each document states its assumptions. The CST models are ready to build, but they have not been solved.
