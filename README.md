# GPS L1 compass research project

This project investigates whether four-point-fed patch antennas and choke-ring ground planes can improve the heading measured by a two-antenna GPS L1 compass. Each end of the baseline has a patch. Four feed points on a patch excite the desired circular polarization. The compass estimates the direction from the rear antenna to the front antenna using carrier-phase measurements.

**Start here.** To see the numerical results immediately, download the simulation atlas, extract it, and open `L1-Results-Atlas/Explore.html`. To understand the derivations, open the four-volume collection. To build the antenna geometry, use the separate CST package. Reading the documents and exploring the saved results require neither Python nor CST.

## Downloads

| Package | Contents and entry point |
|---|---|
| [Four-volume collection](https://chatgpt.com/library?file_id=libfile_31f138e4c31c81919c70b395ef5fc1a7&account_id=personal) | Four topic-specific books, each in DOCX, PDF and Markdown. Also contains the original 1996 patent and publication records. |
| [Simulation results atlas](https://chatgpt.com/library?file_id=libfile_b7e50b31fe548191b1297142d3f3b0c6&account_id=personal) | Interactive case explorer, 30-page results PDF, plots, numerical tables, field arrays, viewer screenshots and reproduction scripts. Start with `L1-Results-Atlas/START-HERE.md`. |
| [CST Studio Suite 2024 project builder](https://chatgpt.com/library?file_id=libfile_49fe2e6aa91481918e8da3d261616d73&account_id=personal) | Six model definitions, Windows builder and field-processing scripts. Start with `Compass-CST-2024/START-HERE.md`. |
| [Original research handbook and study files](https://chatgpt.com/library?file_id=libfile_78855627f8388191a3ea0601a5e1a9e4&account_id=personal) | Integrated handbook in three formats, worked examples, calibration grids, figures and preliminary CST macros. Open `L1-Compass-Handbook.pdf`. Keep `figures/` beside the Markdown edition. |
| [Offline Python wheels for Windows x64](https://chatgpt.com/library?file_id=libfile_b0232ee004b48191b2d3f859af9f9fc1&account_id=personal) | 22 wheels, a hash-pinned dependency list, an installer and a smoke test for standard CPython 3.14.x. |

## Reading the four volumes

Each stem below has a `.docx`, `.pdf` and `.md` edition in the collection. Page counts refer to the PDFs. The **page 20** phase-center derivation and **page 65** CST setup mentioned in the earlier discussion refer to the **original integrated handbook**. The four volumes use their own section numbers.

| Volume | File stem | Pages | Question to follow |
|---|---|---:|---|
| 1 | `Compass-heading` | 128 | How do feed symmetry, reflected signals, baseline length and satellite geometry affect heading? |
| 2 | `Patch-phase-center` | 119 | How do you fit a phase center to a complex angular field, then adjust the feeds? Start with section 2 for the feed-phase derivative. |
| 3 | `PCO-PCV-heading` | 134 | Which calibration errors cancel between antennas, and which bias the heading? Section 2 explains how a bias can pass a residual check. |
| 4 | `Choke-ring-design` | 121 | How do groove dimensions affect fields, and what measurements connect that result to multipath suppression? |

## How the antenna measurement reaches the heading estimate

The **antenna reference point** is a mechanical point you can survey. The **phase-center offset (PCO)** is the displacement from that point to a fitted electrical center. **Phase-center variation (PCV)** is the direction-dependent path error left after fitting that center. At L1, one carrier cycle corresponds to about 190.3 mm of path. One degree of carrier phase therefore corresponds to approximately 0.529 mm.

For a small differential transverse displacement, the heading change in radians is approximately the displacement divided by the horizontal baseline length. For example, moving only the front electrical center 3 mm east on a level, north-facing 1 m baseline produces an apparent heading shift of about 0.172°. Moving both centers east by the same amount preserves their separation. For PCV, each satellite samples a different part of each antenna’s map, so the full heading calculation also needs the relative antenna orientations and the satellite geometry.

## Exploring the computed results

In `Explore.html`, select **Over water**, a **1 m** baseline, **0°** pitch, a **10°** elevation mask, **3 mm** differential PCO and **uncorrected** calibration. Changing assumed ground-echo rejection from **0 dB to 12 dB** reduces modeled RMS heading error from **0.3415° to 0.2095°**. Keeping 12 dB and applying exact correction of the imposed PCO and PCV gives **0.1281°**. Switch to the mast scene to see how little ground-only rejection helps when a local reflector dominates.

| Question | Where to inspect the answer |
|---|---|
| How much do heading error and solution availability change together? | Atlas PDF pp. 3–12, `data/heading-cases.csv` and `data/paired-intervals.csv` |
| Which feed errors change the fitted center or residual map? | pp. 13–18, `data/feed-maps.csv` and `data/feed-tolerances.csv.gz` |
| Does groove depth increase or decrease the upper/lower field contrast? | pp. 19–23, `data/wave-runs.csv` and `figures/wave-cycle.gif` |
| How do satellite motion, material, antenna height and roughness affect the result? | pp. 25–30 and the orbital and surface-response data in `data/` |

The heading study evaluates **3,888 configurations against the same 384 synthetic skies**. Of 1,492,992 case–sky evaluations, 1,282,824 passed the geometry screen. Count the repeated skies when interpreting uncertainty. The 12 dB ground rejection is an **assumption** in the heading model. The separate 2D field solver measures upper/lower field contrast on a finite arc; that value cannot be inserted directly as the rejection of a complete 3D antenna. Screenshots in the atlas show the supplied results viewer. See `METHODS.md` for equations, units, masks and seeds.

## Reproducing the atlas on Windows

1. Install regular **64-bit CPython 3.14.x** with pip and venv. Extract the contents of the wheels archive into a writable directory such as `C:\L1Wheels`.
2. Run `install-offline.cmd` there. It creates `.venv`, installs the local wheels, checks hashes and exercises the installed libraries. For Python 3.14 use the wheel bundle’s lock file, which substitutes pandas 2.3.3 for the atlas’s original 2.2.3 pin.
3. Extract the results archive under a working directory such as `C:\GNSS`. The following commands are for **Command Prompt**. The first block opens the desktop viewer. Closing it returns you to the prompt.

```bat
cd /d C:\GNSS\L1-Results-Atlas
set "L1PY=C:\L1Wheels\.venv\Scripts\python.exe"
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
"%L1PY%" code\view_results.py
```

To regenerate the results, run the following in the same prompt. Use an extracted working copy because these scripts replace generated files. Stop at the first reported error. The sparse wave solves have the highest memory requirements.

```bat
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
```

Open the regenerated `Explore.html` or `Results-Atlas.pdf`. For a numerical check, `Reproduce.md` shows how to recover the over-water **0.2095°** result from the saved per-epoch array. The offline dependency set was resolved for Windows x64; the included smoke test checks native execution on your machine.

## Building and testing the CST models

Extract the complete CST ZIP on a Windows computer with licensed desktop CST Studio Suite 2024. Run `Compass-CST-2024/Build-Projects.cmd`. The builder is designed to generate six editable native projects in a timestamped directory. The supplied assets are model definitions; native generation and solving still require verification in CST. If COM automation is unavailable, follow the manual macro route in `START-HERE.md`.

| Models | Comparison |
|---|---|
| `B_quad_flat` and `D_quad_choke` | First comparison. Hold the four-feed patch fixed and change the ground plane. |
| `A_dual_flat` and `C_dual_choke` | Two-feed controls for distinguishing feed and ground-plane effects. |
| `Pair_flat` and `Pair_choke` | Two four-feed units on a 1 m baseline. Add the actual deck, enclosure or local scatterers when investigating installation effects. |

Start with the flat four-feed model at **1.57542 GHz**. Verify port polarity, geometry and mesh convergence. Solve individual ports with the others matched, then combine their complex fields in quadrature. Check sky-side right-hand circular polarization. Preserve the angular grid, reference origin, power normalization and frequency samples between flat and grooved cases. Export the complex fields and full S-matrix. The project guide documents the CSV columns and how to use `analysis/active_match.py`, `analysis/antenna_fields.py` and `analysis/heading_from_maps.py`.

A hardware heading claim requires two installed antenna responses and an independent heading reference. Compare field residuals against a surveyed baseline over matched sessions, and record both heading error and solution availability.

## Original publications and downloadable alternatives

| Original publication | Access |
|---|---|
| Dong, Williams, Jackson and Basilio (2007), *Phase and Group Delays for Circularly Polarized GPS Microstrip Antennas* | [ION publication record](https://www.ion.org/publications/abstract.cfm?articleID=7282). The publisher lists the full paper at one download credit. |
| Lennen, Hand and Westfall (1996), *GPS receiver with N-point symmetrical feed double-frequency patch antenna*, US5515057A | [Original patent PDF](https://patentimages.storage.googleapis.com/b7/96/06/f161bb6f05a1fb/US5515057.pdf). Also included at `Originals/US5515057A.pdf` in the four-volume ZIP. |
| Tranquilla, Carr and Al-Rizzo (1994), *Analysis of a choke ring groundplane for multipath control in Global Positioning System (GPS) applications* | [IEEE publication record](https://doi.org/10.1109/8.299591). A public full-text original was unavailable for the collection. |

**For the 2007 topic:** Pozar and Duffy (1997), *A Dual-Band Circularly Polarized Aperture-Coupled Stacked Microstrip Antenna for Global Positioning Satellite*. Read the four-point feed layout and Figure 8(b), printed page 1624, for measured L1 group delay at broadside and 60° off broadside. [Full PDF](https://ptacts.uspto.gov/ptacts/public-informations/petitions/1525305/download-documents?artifactId=cfggJGhEHOMORMkyk0Vz3s818VnpMF6cZZaLreSkwmTqDfDQ30KfgY4)

**For the carrier-phase and PCV measurements:** Zhang et al. (2018), *A Broadband Crossed-Slot Circularly Polarized Antenna with Stable Phase Center for GNSS Applications*. Read how the authors compare directional phase against the fitted mean center. Their 5° carrier-phase figure corresponds to about 2.64 mm of L1 path. [Full PDF](https://www.jpier.org/ac_api/download.php?id=18060502)

**For the 1994 topic:** Tripathi, Elmarissi and Caizzone (2025), *Space-efficient vertical choke rings for geodetic-grade multipath mitigation in GNSS antennas*. Figure 10 shows measured L1 patterns; Figure 14 shows the field-test installation. The study compares a standalone antenna, horizontal rings and vertical rings. [Full PDF](https://elib.dlr.de/203857/1/s10291-025-01944-3.pdf)

**Same-author predecessor:** Dong, Jackson, Williams and Basilio (2006), *Phase and Group Delays for Circularly-Polarized Microstrip Antennas*. See session 266, contribution 4. Only the program entry was verified. [Conference program](https://usncursi.org/archive/aps-ursi/2006/HTML/session-index.html)

**Calibration and estimator references:** Bilich and Mader, *GNSS Absolute Antenna Calibration at the National Geodetic Survey*, explains absolute antenna calibration. Teunissen, *Integer least-squares theory for the GNSS compass*, develops the baseline-length-constrained ambiguity estimator. [Calibration PDF](https://geodesy.noaa.gov/pub/abilich/papers/ABilich_ION2010official.pdf) · [GNSS compass estimator PDF](https://gnss.curtin.edu.au/wp-content/uploads/sites/21/2016/11/Teunissen2010Integer.pdf)
