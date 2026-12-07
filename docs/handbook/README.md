# Integrated handbook and overview

| File stem | Formats | What it is |
|---|---|---|
| `L1-Compass-Handbook` | `.docx` `.pdf` `.md` | *Heading accuracy in a GPS L1 compass*: the original integrated research handbook (101 PDF pages) that the four topic volumes were later split from. Part III, the phase-stability and heading derivations, starts on **page 20**. Part V, laboratory and field practice, starts on **page 65**, and its CST 2024 workspace setup is on page 66. |
| `GPS-L1-Compass-overview` | `.docx` `.pdf` `.md` | *The GPS L1 Compass: from a four-point-fed patch and choke rings to a true-north heading*. A 10-page introductory essay covering the whole chain, from patch design through CST to carrier-phase heading. |

The Word edition is the source for each document. The handbook's PDF and Markdown came with the project. The overview's PDF was exported from Word and its Markdown was converted from the Word file. Both Markdown files embed their figures, so they can be read without any other files.

## Reproducing the handbook's numbers

The handbook's figures, CSV tables and scripts are in [`simulation/cst-builder/analysis`](../../simulation/cst-builder/analysis). With the offline environment set up (see the repository README), run these from `simulation/cst-builder`. Here `python` means `offline-python\python-3.14\.venv\Scripts\python.exe`:

    python analysis/reproduce_handbook.py
    python analysis/code/fit_phase_center.py analysis/data/calibration-grid.csv
    python analysis/code/combine_fields.py analysis/data/synthetic-embedded.csv combined-check.csv --sign -1

The first command regenerates every plate into `analysis/data` and `analysis/figures`. The experiments use metres internally for heading and millimetres in the phase-center calibration grid. The two fixed-seed heading studies are independent and rest on different assumptions.

For real CST exports, follow the coordinate, reference and format instructions in the handbook and in `simulation/cst-builder/START-HERE.md`. Verify the sign with a known translation first, and do not use the synthetic reference phasor for arbitrary exports. The handbook's two starter macros (`Build_Flat.bas`, `Build_Choke.bas`) are in `simulation/cst-builder/models/starters`.
