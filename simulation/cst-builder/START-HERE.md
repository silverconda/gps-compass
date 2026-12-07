# GPS L1 compass — CST Studio Suite 2024 project builder
Use a writable Windows copy of this folder (`simulation/cst-builder` in the repository). Double-click **Build-Projects.cmd** on a computer with desktop CST Studio Suite 2024 installed and licensed. The builder asks the registered CST automation server to create six editable Microwave Studio projects, adds the model history, and saves each as a native .cst file in a fresh timestamped folder. Check the CST window's version if several releases are installed. Building and saving are separate from meshing and solving. Native generation and RF performance have not been verified in CST on the author's machine. No solved binary project is supplied.

## Which file to open first
| Model | Ports | Purpose |
|---|---:|---|
| B_quad_flat | 4 | First solve. Four-feed L1 patch on flat finite ground. |
| D_quad_choke | 4 | Same patch with three air grooves. Compare directly with B. |
| A_dual_flat / C_dual_choke | 2 each | Dual-feed RHCP controls for separating feed symmetry from ground effects. |
| Pair_flat / Pair_choke | 8 each | Two complete four-feed units with rear ARP at (0,0,0) and front ARP at (0,1000,0) mm. Positive y is north and positive x is east. These are free-space pair models. Add a measured deck, radome, rail or reflector for installed-platform results. |

If Windows Script Host or COM is unavailable, open an empty **high-frequency 3D antenna project in CST 2024**. In CST's macro editor create a project macro, paste the complete matching file from models/*.bas, and run Main. Save the project under its model name. Each .txt contains the identical History List commands without the macro wrapper. If the installed service pack rejects an object or method, inspect the failing command, perform that operation manually and compare CST's History List. A build that stops midway may leave an open partial model; retry in a new empty project.

## Model and solver setup
The example uses a 49.88 mm square PEC patch, 3.2 mm substrate, relative permittivity 3.55, loss tangent 0.0027, 96 mm ground radius and 12 mm feed radius. Groove radial spans are 54–66, 68–80 and 82–94 mm; nominal depth 47.57 mm. Launches are four or two 50-ohm discrete ports across a 0.25 mm gap below each conducting probe. These launches are preliminary models; connector return loss requires the physical feed network and connectors. Start with the PEC controls and add measured material and copper losses for hardware comparisons.

1. Open B. Inspect a section through both opposite pins, verify ground-to-pin port orientation, substrate cuts and top contact. In D check that grooves have a conducting floor. The pair has ports 1–4 at the rear and 5–8 at the front with identical physical ordering. Adjacent ports start at +x and continue toward +y.
2. Confirm the HF frequency-domain solver, 1.45–1.70 GHz band, absorbing open boundaries on all sides, and adequate free-space padding. Add an L1 surface-current monitor if current plots are wanted. Refine the mesh at the gap, patch edges and groove lips. Double-check that all adaptive passes have converged before exporting.
3. Solve all individual ports with the others matched. Retain the complete complex S matrix and per-excitation complex far fields for every frequency monitor. The model defines 1.57000, 1.57342, 1.57442, 1.57542, 1.57642, 1.57742 and 1.58000 GHz monitors. A sweep of S alone does not produce directional phase vs frequency.
4. Use Combine Results for quadrature. Try 0°,90° for two feeds or 0°,90°,180°,270° for four. Check CST-labeled sky-side RHCP against LHCP. Reverse the progression if needed. Use unit-total incident power (amplitudes 1/sqrt(N)). For the pair, combine just one set of four at a time, with zero incident waves at the other four ports.
5. At L1 inspect absolute realized RHCP/LHCP gain, axial ratio, radiation efficiency, operating reflected power and full angular phase. Export below-horizon and front/back patterns for multipath. For a phase fit use an illuminated sky region with a common origin, angular basis and power normalization. Increase mesh density and open padding independently. Record changes in gain, fitted offset, PCV and predicted heading.

## Export and analyze CST data
Set up the offline Python 3.14 environment once with `offline-python/python-3.14/install-offline.cmd` (see the repository README). No internet access is needed. In the commands below, `py` stands for that environment's interpreter, `offline-python\python-3.14\.venv\Scripts\python.exe`. Run them from this folder (`simulation/cst-builder`). `analysis/requirements.txt` lists the subset of the lock file these scripts import.

**Active match.** Export all ports from CST as 50-ohm Touchstone. For a four-port unit run:

    py analysis/active_match.py B.s4p B-active.csv --phases 0 90 180 270

The output contains active reflection magnitudes, total reflected fraction and accepted fraction. The published antenna model uses no dissipative combiner. For the two-endpoint pair, evaluate each four-port matched submatrix for its local active reflections; count power transferred to the other four matched ports separately when reporting power available for radiation. The script's default equal-amplitude drive is suitable for a single antenna.

**Directional complex fields.** Export per-port complex RHCP and LHCP field voltages (common electric-field units at a common distance, identical incident-power normalization). Convert CST's ASCII columns to a rectangular CSV with the following header for four feeds:

    freq_ghz,az_deg,el_deg,ref_re,ref_im,r1_re,r1_im,r2_re,r2_im,r3_re,r3_im,r4_re,r4_im,l1_re,l1_im,l2_re,l2_im,l3_re,l3_im,l4_re,l4_im

For two feeds omit 3 and 4. A row is a unique frequency, azimuth and elevation. Join exports by those three keys. If field magnitude M and phase P in degrees are given, use real = M*cos(P*pi/180) and imaginary = M*sin(P*pi/180) after converting to linear field units. Absolute gain in dBic alone cannot supply this input. In this model azimuth = (90° − CST phi) modulo 360° and elevation = 90° − CST theta. Include one complete 0–355° azimuth sweep in 5° steps and several elevations, e.g. 10–85° in 5° steps. Omit duplicate seam and pole. Export finer sampling where required and compare results; the phase must be adequately sampled both angularly and in frequency.

The reference columns specify a characterized directional phase standard in the identical polarization basis. Use (1,0) only for fields already transformed to a consistent zero-phase calibration basis. For installed pair data, first set the phase origin to the corresponding local ARP per excitation group or analytically remove its known translation using a validated sign. Retain local installed scattering. Otherwise the geometric baseline is counted twice. Use the in-GUI or separately calibrated absolute gains for coverage; the processor outputs raw relative field magnitudes.

    py analysis/antenna_fields.py B-fields.csv B-results --phases 0 90 180 270 --sign -1

Verify the sign with a known rigid translation first. The output folder must be new. The output includes per-frequency AR, circular discrimination, L1 PCO/PCV and reference-relative directional delay if the L1 frequency is bracketed. Delay assumes positive-time phasors and frequency-continuous phase; check a known delay, sufficient sample spacing, reference-delay removal and phase convention before interpreting it. A per-direction frequency-independent branch shift does not affect the local phase derivative. Check phase slopes against finer frequency spacing to catch aliasing.

**Heading from real maps.** Export both endpoint groups separately, reindexing each to local port numbers 1–4, then run antenna_fields on each. Use both endpoints of the same installation. Input range maps retain PCO and PCV. For a level, one-metre north-pointing platform run:

    py analysis/heading_from_maps.py rear-results/L1-map.csv front-results/L1-map.csv examples/sky.csv --baseline-m 1 --heading-deg 0

The output is deterministic heading bias from the supplied maps, assuming correct integers and equal-variance independent antenna-differenced ranges before satellite differencing. The code performs azimuth-periodic bilinear interpolation and refuses extrapolation beyond the elevation mask. Set --front-yaw-deg only when the map is expressed in a physically rotated local antenna frame; leave it at zero if both exported maps are already in platform axes. For tilt, transform satellite directions into the full body frame first. This tool does not model acquisition, ambiguity false-fixes, outages or independent truth. Compare predictions with synchronized field data for a hardware accuracy claim.

## Handbook result map
| Handbook group | Reproduction route |
|---|---|
| Part II geometry, modes and match | Models A–D; CST currents, S and combined complex fields. Sweep side 48–52 mm, feed radius 8–16 mm and groove depth 38–54 mm; preserve the floor and compare before and after retuning. |
| Part III PCO, PCV and group-delay derivations | CST phase-referenced fields and antenna_fields.py. Translate one whole standalone assembly by a known displacement to verify sign and origin. |
| Atlas plates 1–7 | reproduce_handbook.py regenerates carrier, projection, patch, ellipse, modal feed-error, delay and stub curves. Their idealized formulas serve as controls for CST. |
| Atlas plates 8–13 | Same runner regenerates echo, reflector-height, harmonic PCV, vertical conditioning, offset-to-heading and antenna rotation cases. Use installed fields plus a path model to replace the assumed echo ratios. |
| Atlas plates 14–18 | Same runner regenerates satellite geometry, Monte Carlo, error correlation, echo attenuation and baseline inclination. These depend on navigation/propagation assumptions external to CST. |
| Paired 2,000-sky experiment and bounded feed trim | Same runner rebuilds the published synthetic tables and plots. Feed actual embedded fields into the same field-sensitivity equations for hardware-specific trimming. |
| Measured heading, absolute calibration, time to fix | Requires surveyed truth, receiver logs and/or chamber calibration. CST predicts antenna response only. |

To reproduce every handbook numerical study and its figures:

    py analysis/reproduce_handbook.py
    py examples/test_pipeline.py

Outputs go to analysis/data and analysis/figures. Running the first command replaces generated outputs there. The included reference summary in examples/ is the handbook's paired-heading table. The second command tests the export processor and heading mapping with an independent algebraic two-port/four-port fixture, a known delay, a known displacement and two identical maps.

## Verification delivered
The Python reference runs and the independent translation, delay and cancellation checks were executed. Geometry-source checks covered the port count, placement commands, groove cuts and monitor definitions for all six cases. CST is needed to validate macro syntax for the installed service pack, solid contacts, mesh, convergence and RF results. No solver output is prepopulated. Control values come exclusively from the included numerical examples.
