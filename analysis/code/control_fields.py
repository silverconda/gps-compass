"""Construct algebraic embedded fields for verifying phase conventions and combination."""
from pathlib import Path
import numpy as np
from experiments import L
from combine_fields import combine
from fit_phase_center import fit
root=Path(__file__).resolve().parents[1]/'data'
t=np.genfromtxt(root/'calibration-grid.csv',delimiter=',',names=True)
ref=np.exp(1j*np.deg2rad(t['az_deg']))
net=ref*np.exp(-1j*2*np.pi*t['range_mm']/(1000*L))
cols=[t['az_deg'],t['el_deg']];names=['az_deg','el_deg']
for i in range(4):
    v=.5*net*np.exp(-1j*np.pi*i/2)
    cols.extend([v.real,v.imag]);names.extend([f're{i+1}',f'im{i+1}'])
cols.extend([ref.real,ref.imag]);names.extend(['ref_re','ref_im'])
p=root/'synthetic-embedded.csv';q=root/'synthetic-combined.csv'
np.savetxt(p,np.column_stack(cols),header=','.join(names),comments='',delimiter=',')
combine(p,q,[0,90,180,270],-1)
assert np.allclose(fit(q)[0],[7,3,-2,6])
