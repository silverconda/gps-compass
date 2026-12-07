"""Rebuild handbook figures and CSVs with the current Python interpreter."""
from pathlib import Path
import os
import subprocess
import sys
root=Path(__file__).resolve().parent
env=dict(os.environ,MPLBACKEND="Agg")
for name in ['experiments','differential_trial','control_fields','more_figures','trim_trial','geometry_illustrations']:
    subprocess.run([sys.executable,str(root/'code'/f'{name}.py')],cwd=root,env=env,check=True)
print("Results in",root/'data',"and",root/'figures')
