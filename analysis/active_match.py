"""Compute active reflection for CST Touchstone files at equal real 50-ohm references."""
from pathlib import Path
import argparse
import numpy as np
def calculate(S,phases):
    a=np.exp(1j*np.deg2rad(phases))/np.sqrt(len(phases))
    if S.shape[1:]!=(len(a),len(a)):raise ValueError('Phase count must equal port count')
    b=S@a
    return np.abs(b/a),np.sum(np.abs(b)**2,axis=1)
if __name__=='__main__':
    import skrf
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('touchstone',type=Path);p.add_argument('output',type=Path);p.add_argument('--phases',nargs='+',type=float,required=True)
    a=p.parse_args();n=skrf.Network(str(a.touchstone))
    if not np.allclose(n.z0,50):raise ValueError('Export real 50 ohm port normalization')
    gamma,r=calculate(n.s,a.phases)
    np.savetxt(a.output,np.column_stack([n.f/1e9,gamma,r,1-r]),delimiter=',',header=','.join(['freq_ghz']+[f'active_gamma_abs_{i+1}' for i in range(n.nports)]+['reflected_fraction','accepted_fraction']),comments='')
