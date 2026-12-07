# GPS L1 compass simulation results atlas

Open **Explore.html** in this folder. It works offline. Select a reflector scene, baseline, pitch, elevation mask, transverse phase-center offset, calibration state and ground rejection. The metrics, bars and table change together. The Figure gallery includes the antenna drawing and an animated phase cycle. **Results-Atlas.pdf** is the printable edition. The screenshots folder contains four captures from the supplied Qt desktop viewer displaying actual computed results.

## Where to look first

| Research question | Result |
|---|---|
| Which surroundings give the largest benefit from rejecting a ground echo? | PDF pp. 3–10, paired-intervals.csv and the case explorer |
| What does satellite exclusion cost? | pp. 11–12; pp. 25–27 add an evolving constellation with a Bogotá-coordinate example |
| How large is the phase-center tolerance? | p. 13; pp. 15–18 compare two and four imperfect feed contributions |
| How do the patch dimensions influence resonance? | p. 14 and patch-sizing.csv |
| What happens to the field around the three grooves? | pp. 19–23, wave-cycle.gif, field-0.npz and field-48.npz |
| Does published hardware show tradeoffs? | p. 24, with the paper linked below |
| How do material, incidence, roughness and height change a reflected signal? | pp. 28–30, surface-response.csv.gz and single-ray-material-cases.csv |
| How accurate is the homogeneous-air control? | free-space-validation.csv; comparison with a complex Hankel function described in METHODS.md |

## Results at a glance

For one level metre, a 10° mask, a 3 mm differential PCO and uncorrected maps, the table gives RMS heading error over the accepted paired skies. The counterfactual changes only the ground-ray voltage by a factor of 10^(−12/20) = 0.2512. Wall and local reflections remain present.

| Modeled scene | Accepted skies / 384 | 0 dB (°) | 12 dB (°) | Paired RMS reduction (°), 95% bootstrap interval |
|---|---:|---:|---:|---|
| Open field | 384 | 0.1942 | 0.1942 | −0.00001 [−0.00095, 0.00096] |
| Metal roof | 384 | 0.3178 | 0.2100 | 0.1078 [0.0867, 0.1318] |
| Over water | 384 | 0.3415 | 0.2095 | 0.1320 [0.1101, 0.1525] |
| Beside facade | 381 | 0.3128 | 0.2960 | 0.0168 [0.0074, 0.0262] |
| Street canyon | 202 | 0.9282 | 0.8327 | 0.0955 [0.0447, 0.1447] |
| Mast beside front antenna | 384 | 0.3271 | 0.3217 | 0.0054 [−0.0004, 0.0114] |

The open-field interval spans zero. For the mast scene, reducing just the ground echo leaves the dominant local reflection untreated. In the canyon, rejection helps the accepted population, but about half of the candidate skies fail the geometry screen. For the water case, exact correction of the imposed phase-center errors after 12 dB ground rejection lowers RMS further to 0.1281°. This is an ideal-calibration counterfactual.

At 5° phase-error SD, 0.75 dB amplitude-error SD and 6 mm effective per-arm displacement SD, the feed surrogate's 95th-percentile RMS PCV is 1.989 mm for two arms and 1.404 mm for four. The assumed independent manufacturing errors and modal weights matter to this comparison. Symmetry of a real patch must be evaluated with its embedded complex patterns.

At L1, the 2D model with 3 mm grid and 336 mm absorbing layer gives upper/lower finite-radius sector contrasts of 17.49 dB for flat ground, 8.94 dB for 24 mm grooves, and 30.18 dB for 48 mm grooves. Changing the absorber from 432 to 576 mm changes the 48 mm result from 30.151 to 30.115 dB. Depth can hurt or help. This sector contrast is distinct from antenna gain, far-field front/back ratio and carrier tracking accuracy.

## What these experiments establish

The paired studies test how assumed changes propagate through a stated model. The 2D solver independently solves a field equation for a cross-section. Its results were **not** used to set the 12 dB input to the heading experiments. The PDF makes that separation explicit. The source and geometry do not represent a three-dimensional quad-fed radiator or the specified CST feed launch. No CST runs, CST screenshots, VNA measurements, chamber measurements or surveyed receiver observations were obtained for this atlas.

For a prototype claim, take the flat and grooved projects built from `simulation/cst-builder`. Export complex installed RHCP/LHCP patterns for both endpoints with the same origin, basis, directional grid and power reference. Replace assigned phase and ray responses with those exports, retaining common skies. Check the predicted bias and availability against a surveyed baseline over matched field sessions. The 2025 comparison offers a practical example of chamber and field measurements on a different antenna.

## Sources for comparison

- Veenu Tripathi, Wahid Elmarissi and Stefano Caizzone, *Space-efficient vertical choke rings for geodetic-grade multipath mitigation in GNSS antennas*, GPS Solutions (2025), especially Table 1 and Figs. 10–14. https://elib.dlr.de/203857/1/s10291-025-01944-3.pdf
- Andria Bilich and Gerald L. Mader, *GNSS Absolute Antenna Calibration at the National Geodetic Survey* (2010). For orientation conventions, full-sky calibration maps and measurement repeatability. https://geodesy.noaa.gov/pub/abilich/papers/ABilich_ION2010official.pdf
