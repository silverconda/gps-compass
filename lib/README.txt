GPS L1 compass | offline Python wheel bundle
Target: Windows 10/11 x64, standard CPython 3.14.x, with pip and venv
(defaults in the official Python installer). Use the regular build.
These compiled packages target x64 Windows. The free-threaded 3.14t,
ARM64-native and 32-bit interpreters use different wheels.

Extract the complete ZIP to a short writable path such as C:\L1Wheels.
Double-click install-offline.cmd. It creates .venv alongside the installer,
uses only the local wheels, checks hashes and dependencies, and exercises
the numerical libraries, graphics backend, PDF/Word handling and Qt.
No network, compiler or administrator privileges are needed for the pip step.
Use a fresh folder for the first installation. Keep the folder in place.

Run a project script from Command Prompt with the environment's Python,
for example (adjust both paths to match your extracted projects):
  set PYTHONUTF8=1
  C:\L1Wheels\.venv\Scripts\python.exe C:\Research\L1-Results-Atlas\code\view_results.py

To install in an existing standard 3.14 environment instead, activate it,
open Command Prompt in the extracted wheel folder, and run:
  python check_target.py
  python -m pip install --no-index --find-links=wheels --only-binary=:all: --require-hashes -r requirements-win314.txt
  python -m pip check
  python smoke_test.py

Scope
- NumPy, SciPy, pandas: numerical models and data.
- Matplotlib and Pillow: figures, animation and image export.
- scikit-rf: Touchstone network analysis.
- PyQt5, PyQt5-Qt5 and PyQt5-sip: desktop viewer and capture.
- python-docx and PyMuPDF: document assembly and PDF inspection.
- requirements-win314.txt pins the full dependency closure with SHA-256 hashes.
  pandas 2.3.3 replaces the original atlas pin of 2.2.3 for Python 3.14.
  Use this bundle's lock file for installation. Project source and simulation
  outputs are in the earlier project ZIPs. The separate CST application and
  license are needed only for CST-specific work. External authoring tools
  such as office converters are separate applications.
