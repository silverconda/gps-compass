"""Combine RHCP embedded fields in a common polarization reference.
CSV columns: az_deg,el_deg,re1,im1,...,re4,im4,ref_re,ref_im.
Reference is a known zero-directional-phase standard in the same basis.
Produces range relative to this standard. Choose sign by translation test."""
import argparse
from pathlib import Path
import numpy as np
from fit_phase_center import fit
def combine(path,output,phases,sign):
    t=np.genfromtxt(path,delimiter=",",names=True,ndmin=1)
    az,el=t["az_deg"]%360,t["el_deg"]
    azs,els=np.unique(az),np.unique(el)
    order=np.lexsort((az,el)); shape=(len(els),len(azs))
    if len(t)!=np.prod(shape) or len(np.unique(np.column_stack([az,el]),axis=0))!=len(t):
        raise ValueError("Complete rectangular grid with unique directions required")
    for axis in [azs,els]:
        if len(axis)<2 or not np.allclose(np.diff(axis),np.diff(axis)[0]):
            raise ValueError("Expected a regular angular grid")
    F=np.column_stack([t[f"re{i}"]+1j*t[f"im{i}"] for i in range(1,5)])
    w=.5*np.exp(1j*np.deg2rad(phases)); total=F@w
    ref=t["ref_re"]+1j*t["ref_im"]
    if not np.isfinite(np.column_stack([total,ref,el,az])).all():raise ValueError("Nonfinite field")
    for f in [total,ref]:
        if abs(f).max()==0 or abs(f).min()<1e-4*abs(f).max():raise ValueError("Grid contains a null; select a connected illuminated region")
    angle=np.angle((total*np.conj(ref))[order].reshape(shape))
    a=np.unwrap(np.unwrap(angle,axis=1),axis=0);b=np.unwrap(np.unwrap(angle,axis=0),axis=1)
    if np.max(abs(a-b))>1e-5:raise ValueError("Unwrap inconsistent along alternative paths")
    if np.any(abs(np.diff(a,axis=0))>=np.pi) or np.any(abs(np.diff(a,axis=1))>=np.pi):
        raise ValueError("Ambiguous angular sampling")
    q=sign*(299792458/1575420000)*1000*a.ravel()/(2*np.pi)
    np.savetxt(output,np.column_stack([az[order],el[order],q]),delimiter=",",header="az_deg,el_deg,range_mm",comments="")
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("csv");p.add_argument("output")
    p.add_argument("--phases",nargs=4,type=float,default=[0,90,180,270])
    p.add_argument("--sign",type=int,choices=[-1,1],required=True)
    a=p.parse_args()
    if Path(a.csv).resolve()==Path(a.output).resolve():p.error("Choose a separate output file")
    combine(a.csv,a.output,a.phases,a.sign)
    print("PCO fit [c,E,N,U], RMS, peak, condition:",fit(a.output))
