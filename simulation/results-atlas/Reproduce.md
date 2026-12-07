# Reproduce the atlas

Keep the folder structure. To inspect results, open Explore.html or Results-Atlas.pdf directly; neither requires installation. To recalculate, use the offline Python 3.14 environment from `offline-python/python-3.14` (the versions in requirements.txt are the subset of its lock file these scripts import). Scripts overwrite their own generated files in data/ and figures/, so work in a copy of this folder or restore the committed outputs afterwards with `git checkout -- simulation/results-atlas`. The direct sparse scattering solves require more memory than the other scripts; the widest absorber is the most demanding case.

Run these commands from this folder, in order:

    python code/navigation.py
    python code/statistics.py
    python code/hardware.py
    python code/reflections.py
    python code/orbits.py
    python code/waves.py
    python code/control.py
    python code/atlas.py
    python code/visuals.py
    python code/explorer.py

Optional: install PyQt5 to use the desktop viewer and to capture its actual window:

    python code/view_results.py
    python code/view_results.py --capture

The numerical seeds are set in each script. The replay uses no real-time network inputs. Published comparison numbers appear only on their own plate. For deterministic timing and reasonable performance on heavily threaded systems use OPENBLAS_NUM_THREADS=1 before running the scripts. Different sparse solver libraries can cause small floating-point differences.

For numerical access:

    import numpy as np, pandas as pd
    cases = pd.read_csv('data/heading-cases.csv')
    raw = np.load('data/epoch-errors.npz')['error_deg']
    row = cases.query("scene == 'Over water' and baseline_m == 1 and pitch_deg == 0 and mask_deg == 10 and pco_mm == 3 and calibrated == 0 and ground_atten_db == 12").iloc[0]
    errors = raw[int(row['case'])]
    print(np.sqrt(np.nanmean(errors**2)), row['rms_deg'])

This gives about 0.20953°. The file's float32 per-epoch representation is compared with the float64 case aggregates. The code verifies the RMS relationship for all 3,888 rows.
