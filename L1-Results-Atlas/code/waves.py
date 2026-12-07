"""TM (out-of-plane H) 2-D scalar FDFD in air around a finite perfect conductor.
Grid graph Neumann conductor faces, damped exterior layer, zero field at box edge.
The impressed scalar source is a line source; no patch, probes or polarization metric."""
from pathlib import Path
import numpy as np,pandas as pd
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
from scipy.interpolate import RegularGridInterpolator
R=Path(__file__).resolve().parents[1];DATA=R/'data'
def solve(depth=48,step=3,frequency=1.57542,pad=120,free_space=False):
    x=np.arange(-252-pad,253+pad,step,dtype=float);z=np.arange(-198-pad,199+pad,step,dtype=float)
    X,Z=np.meshgrid(x,z);ground=(abs(X)<=96)&(Z<=0)&(Z>=-50)
    for inner in [54,68,82]:
        ground&=~((abs(X)>=inner)&(abs(X)<inner+12)&(Z> -depth))
    if free_space:ground[:]=False
    air=~ground;air[[0,-1],:]=False;air[:,[0,-1]]=False
    idx=np.full(X.shape,-1);idx[air]=np.arange(air.sum());row=idx[air];ii,jj=np.where(air)
    k=2*np.pi*frequency*1e6/299792458 # rad/mm
    sponge=np.maximum(np.maximum((abs(X)-252)/pad,(abs(Z)-198)/pad),0)**2
    diag=(k*step)**2*(1+3j*sponge[air]);rows=[];cols=[];vals=[]
    for v,w in [(0,1),(0,-1),(1,0),(-1,0)]:
        nb=idx[ii+v,jj+w];use=nb>=0
        diag-=~ground[ii+v,jj+w]
        rows.append(row[use]);cols.append(nb[use]);vals.append(np.ones(use.sum()))
    rows.append(row);cols.append(row);vals.append(diag)
    M=coo_matrix((np.concatenate(vals),(np.concatenate(rows),np.concatenate(cols))),shape=(len(row),)*2).tocsc()
    src=np.exp(-((X/6)**2+((Z-12)/5)**2));rhs=src[air];rhs/=rhs.sum()
    s=spsolve(M,rhs);field=np.full(X.shape,0j);field[air]=s
    ang=np.arange(-180,180.5,.5);a=np.deg2rad(ang)
    arc=RegularGridInterpolator((z,x),field)(np.c_[175*np.cos(a),175*np.sin(a)])
    scale=np.max(abs(arc))
    metric=10*np.log10(np.mean(abs(arc[abs(ang)<=45])**2)/np.mean(abs(arc[abs(ang)>=135])**2))
    residual=np.linalg.norm(M@s-rhs)/np.linalg.norm(rhs)
    return dict(x=x,z=z,field=field,ground=ground,ang=ang,arc=arc,scale=scale,metric=metric,residual=residual)
def main():
    rows=[];curves=[]
    cases={(depth,3,f,120) for depth in [0,12,24,36,42,48] for f in [1.45,1.50,1.55,1.57542,1.60,1.65,1.70]}
    cases.update((d,h,1.57542,p) for d in [0,48] for h in [2,3,4] for p in [120,168])
    cases.update((d,3,f,336) for d in [0,12,24,36,42,48] for f in [1.45,1.50,1.55,1.57542,1.60,1.65,1.70])
    cases.update((d,3,1.57542,p) for d in [0,48] for p in [240,336,432,576])
    for d,h,f,p in sorted(cases):
        v=solve(d,h,f,p);rows.append([d,h,f,p,v['metric'],v['residual']])
        curves.extend(zip([d]*len(v['ang']),[h]*len(v['ang']),[f]*len(v['ang']),[p]*len(v['ang']),v['ang'],v['arc'].real,v['arc'].imag))
        if h==2 and f==1.57542 and p==168:np.savez_compressed(DATA/f'field-{d}.npz',**{k:v[k] for k in ['x','z','field','ground']})
    pd.DataFrame(rows,columns=['depth_mm','grid_mm','GHz','absorber_mm','upper_lower_arc_db','linear_system_residual']).to_csv(DATA/'wave-runs.csv',index=False)
    pd.DataFrame(curves,columns=['depth_mm','grid_mm','GHz','absorber_mm','angle_deg','H_re','H_im']).to_csv(DATA/'wave-arcs.csv.gz',index=False)
if __name__=='__main__':main()
