# Offline Python kits (Windows x64)

Everything needed to run the simulations without internet access: the Python installers, every wheel, hash-pinned lock files, installers and smoke tests. `SHA256SUMS.txt` lists a SHA-256 for every file here. Check it in Git Bash with `sha256sum -c SHA256SUMS.txt`.

| Folder | Use it for | Contents |
|---|---|---|
| [`python-3.14`](python-3.14/README.txt) | **All simulations** in `simulation/` (required) | Python 3.14.10 installer, 22 wheels, `install-offline.cmd`, lock file, smoke test |
| `python-3.4-legacy` | Optional. A Python 3.4 demo and inspecting saved CSVs on very old systems | Python 3.4.4 MSI, 12 wheels, `install-legacy.cmd`, `echo_sweep.py` |

## Python 3.14 (main environment)

1. Run `python-3.14\python-3.14.10-amd64.exe` with the default options (pip and venv included). Skip the optional debug downloads. If a regular x64 CPython 3.14 is already installed, skip this step.
2. Run `python-3.14\install-offline.cmd`. If several Pythons are installed, pass the 3.14 interpreter explicitly: `install-offline.cmd "C:\path\to\python.exe"`.
3. The environment is `offline-python\python-3.14\.venv\Scripts\python.exe` (ignored by git).

| Package | Version | Needed by |
|---|---|---|
| numpy | 2.3.5 | everything |
| scipy | 1.17.0 | results atlas (sparse wave solver, interpolation, Hankel functions) |
| pandas | 2.3.3 | results atlas |
| matplotlib | 3.10.8 | figures and the atlas PDF |
| pillow | 13.0.0 | atlas images and GIF |
| PyQt5 | 5.15.11 (with PyQt5-Qt5 5.15.2, PyQt5-sip 12.20.1) | desktop results viewer |
| scikit-rf | 2.3.0 | Touchstone import in `active_match.py` |
| python-docx, PyMuPDF | 1.2.0, 1.28.2 | working with the docs (not used by the simulations) |
| contourpy, cycler, fonttools, kiwisolver, lxml, packaging, pyparsing, python-dateutil, pytz, typing-extensions, tzdata | see lock | dependencies |

The lock covers the full dependency closure (`pip check` passes), and every simulation script only imports packages from it.

## Python 3.4 (optional legacy kit)

Python 3.4 is end-of-life. Its wheels (numpy 1.15.4, scipy 1.2.3, pandas 0.21.0, matplotlib 2.1.2, Pillow 5.4.1) **cannot run the main simulations**: the code uses the `@` matrix operator (Python 3.5+) and NumPy's `default_rng` (NumPy 1.17+). The kit runs `echo_sweep.py`, a small 3.4-compatible model of single-reflector carrier-range error versus elevation for a 1.2 m antenna height, and can read the saved CSV results.

1. Install `python-3.4-legacy\python-3.4.4.amd64.msi` (include pip).
2. Run `python-3.4-legacy\install-legacy.cmd`, or `install-legacy.cmd "D:\Python34\python.exe"` if the launcher cannot find it. It writes `echo-sweep.csv` and `echo-sweep.png` (ignored by git).

Keep the repository at a short path such as `C:\Compass-CST-2024`. Python 3.4 cannot handle Windows paths longer than 260 characters, and pip's temporary folders hit that limit when the checkout is nested deeply.
