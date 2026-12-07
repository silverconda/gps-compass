The ZIP contains a Windows project builder for CST Studio Suite 2024, six antenna configurations, and the Python scripts that reproduce the handbook’s numerical results. CST was unavailable here, so native .cst creation and electromagnetic solves remain unverified. I ran the Python studies and confirmed that the paired-heading summary matches the handbook.

To start: Extract the ZIP, open START-HERE.md, and run Build-Projects.cmd on your Windows computer with CST 2024 installed. The builder is designed to save six editable .cst files. Individual macros are also included for use through CST’s macro editor.
Start with	What the comparison tells you
B_quad_flat and D_quad_choke	How adding choke rings changes the same four-feed patch. Compare RHCP/LHCP patterns, active mismatch, and directional phase.
A_dual_flat and C_dual_choke	Together with B and D, these controls let you separate the effect of feed architecture from the effect of ground-plane geometry.
Pair_flat and Pair_choke	How two complete antenna assemblies behave on a one-metre baseline. Export each endpoint’s complex field to estimate differential phase-center and heading bias.


Run B and D first. They give you the clearest initial experiment because the patch and feeds stay fixed while the ground plane changes. After solving, the included analysis tools turn your exported fields into phase-center offset, phase-center variation, and a predicted heading bias for a supplied satellite geometry.

As a check on that last step, I imposed a known 3 mm sideways offset on a one-metre baseline. The analysis recovered 0.17174° of heading bias and zero bias for two identical maps. That verifies the numerical conversion. The heading improvement attributable to your choke-ring design will come from your CST fields and, ultimately, comparison against a surveyed baseline.