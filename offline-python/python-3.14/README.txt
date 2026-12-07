GPS L1 compass | offline Python 3.14 environment (Windows 10/11 x64)

Everything needed is in this folder; no internet access is required.

  python-3.14.10-amd64.exe   official python.org installer (Authenticode-signed)
  wheels\                    22 locked wheels for CPython 3.14 / win_amd64
  requirements-win314.txt    hash-pinned lock of the full dependency closure
  install-offline.cmd        creates .venv here and installs the wheels
  check_target.py            refuses any interpreter other than x64 CPython 3.14
  smoke_test.py              exercises every installed library

1. Install Python (skip if a regular 64-bit CPython 3.14.x is already present)
   Run python-3.14.10-amd64.exe. Keep pip and venv selected (the defaults).
   Skip the optional debug symbols/binaries: those are downloaded and are not
   needed. Use the regular build, not free-threaded 3.14t, ARM64 or 32-bit.

2. Create the environment
   Double-click install-offline.cmd, or pass the interpreter explicitly when
   several Pythons are installed:
     install-offline.cmd "%LocalAppData%\Programs\Python\Python314\python.exe"
   It creates .venv in this folder, installs only from wheels\ with
   --no-index --require-hashes, runs pip check and the smoke test.
   No compiler or administrator rights are needed. Re-running is safe.

3. Use it
   The interpreter is offline-python\python-3.14\.venv\Scripts\python.exe.
   See the repository README for the commands that run each simulation.

Installing into an existing 3.14 environment instead (Command Prompt, here):
  python check_target.py
  python -m pip install --no-index --find-links=wheels --only-binary=:all: --require-hashes -r requirements-win314.txt
  python -m pip check
  python smoke_test.py

What the libraries are for
- NumPy, SciPy, pandas: numerical models and data tables.
- Matplotlib and Pillow: figures, the atlas PDF, animation and image export.
- scikit-rf: Touchstone S-parameter import (simulation/cst-builder/analysis/active_match.py).
- PyQt5, PyQt5-Qt5, PyQt5-sip: the desktop results viewer (results-atlas/code/view_results.py).
- python-docx and PyMuPDF: document assembly and PDF inspection (not needed by
  the simulations themselves, kept for working with the docs).
pandas 2.3.3 replaces the atlas's original 2.2.3 pin, which has no 3.14 wheel.
The CST application and licence are needed only for CST-specific work.
