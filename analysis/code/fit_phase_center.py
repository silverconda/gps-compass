"""Fit a directionally calibrated, unwrapped receiver range pattern in mm.
Input CSV: az_deg,el_deg,range_mm; optional additional columns ignored.
Assumes a regular grid of azimuth/elevation cell centers and no duplicated seam or pole."""
import argparse
import numpy as np
def fit(path):
    a=np.genfromtxt(path,delimiter=",",names=True,ndmin=1)
    az,el,q=(a[k] for k in ["az_deg","el_deg","range_mm"])
    if not np.isfinite(np.column_stack([az,el,q])).all():raise ValueError("Nonfinite sample")
    if np.any((el<0)|(el>=90)):raise ValueError("Use sky cell centers below the pole")
    if len(set(zip(az%360,el)))!=len(q):raise ValueError("Duplicate sky direction")
    az,el=np.deg2rad(az),np.deg2rad(el)
    X=np.column_stack([np.ones(len(q)),-np.cos(el)*np.sin(az),-np.cos(el)*np.cos(az),-np.sin(el)])
    w=np.cos(el); sw=np.sqrt(w)
    coef,_,rank,s=np.linalg.lstsq(X*sw[:,None],q*sw,rcond=None)
    if rank<4:raise ValueError("Offset not observable on supplied grid")
    v=q-X@coef
    return coef,np.sqrt(np.average(v*v,weights=w)),np.max(abs(v)),s[0]/s[-1]
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("csv")
    b,r,m,c=fit(p.parse_args().csv)
    print("constant, east, north, up [mm]:",b)
    print("PCV weighted RMS / maximum absolute [mm]:",r,m)
    print("weighted condition number:",c)
