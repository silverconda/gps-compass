"""Validate 2D solver against the outgoing cylindrical solution in homogeneous air."""
from pathlib import Path
import numpy as np,pandas as pd
from scipy.special import hankel1
from scipy.interpolate import RegularGridInterpolator
from waves import solve
D=Path(__file__).resolve().parents[1]/'data'
def main():
    v=solve(0,3,1.57542,336,True)
    r=np.arange(45.,162,3);points=np.column_stack([np.full(len(r),12.),r])
    num=RegularGridInterpolator((v['z'],v['x']),v['field'])(points)
    exact=hankel1(0,2*np.pi*1575420000/299792458*r/1000)
    i=np.flatnonzero(r==90)[0];num=num/num[i];exact=exact/exact[i]
    amp=20*np.log10(abs(num/exact));phase=np.rad2deg(np.angle(num/exact))
    pd.DataFrame(dict(radius_mm=r,numeric_abs=abs(num),analytic_abs=abs(exact),amplitude_error_db=amp,phase_error_deg=phase)).to_csv(D/'free-space-validation.csv',index=False)
    assert np.max(abs(amp))<.2 and np.max(abs(phase))<2
    print('Free-space maximum amplitude/phase discrepancy:',np.max(abs(amp)),np.max(abs(phase)))
if __name__=='__main__':main()
