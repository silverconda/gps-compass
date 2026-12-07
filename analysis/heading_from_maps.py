"""Fixed-integer heading bias attributable to two installed, level antenna range maps."""
import argparse
from pathlib import Path
import numpy as np
def lookup(path,az,el):
    d=np.genfromtxt(path,delimiter=',',names=True,ndmin=1)
    coords=np.column_stack([d['el_deg'],d['az_deg']%360])
    e,a=np.unique(coords[:,0]),np.unique(coords[:,1])
    if min(len(a),len(e))<2 or len(d)!=len(e)*len(a) or len(np.unique(coords,axis=0))!=len(d):raise ValueError('Incomplete map')
    if not np.allclose(np.diff(np.r_[a,a[0]+360]),360/len(a)):raise ValueError('Need regularly spaced full azimuth coverage')
    if np.min(el)<e[0] or np.max(el)>e[-1]:raise ValueError('Satellite outside calibrated elevation mask')
    v=d['range_mm'][np.lexsort((coords[:,1],coords[:,0]))].reshape(len(e),len(a))
    az=(az-a[0])%360/(360/len(a));j=np.floor(az).astype(int)%len(a);s=az-np.floor(az)
    i=np.clip(np.searchsorted(e,el,side='right')-1,0,len(e)-2);t=(el-e[i])/(e[i+1]-e[i])
    interp=lambda k:(1-s)*v[k,j]+s*v[k,(j+1)%len(a)]
    return ((1-t)*interp(i)+t*interp(i+1))/1000
def trial(rear,front,sky,length,head,rotation):
    az,el=sky.T
    delta=lookup(front,az-head-rotation,el)-lookup(rear,az-head,el)
    a,e=np.deg2rad(az),np.deg2rad(el);u=np.column_stack([np.cos(e)*np.sin(a),np.cos(e)*np.cos(a),np.sin(e)])
    ref=np.argmax(el);D=np.delete(np.eye(len(a))-np.eye(len(a))[ref],ref,axis=0)
    H=-D@u;T=np.linalg.cholesky(D@D.T)
    error,_,rank,_=np.linalg.lstsq(np.linalg.solve(T,H),np.linalg.solve(T,D@delta),rcond=None)
    if rank<3 or length<=0:raise ValueError('Need full-rank geometry and positive baseline')
    b=length*np.array([np.sin(np.deg2rad(head)),np.cos(np.deg2rad(head)),0])
    return error, (np.rad2deg(np.arctan2(*(b+error)[:2]))-head+180)%360-180
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ['rear','front','sky']:p.add_argument(arg,type=Path)
    p.add_argument('--baseline-m',type=float,default=1);p.add_argument('--heading-deg',type=float,default=0);p.add_argument('--front-yaw-deg',type=float,default=0)
    a=p.parse_args();d=np.genfromtxt(a.sky,delimiter=',',names=True,ndmin=1)
    err,angle=trial(a.rear,a.front,np.column_stack([d['az_deg'],d['el_deg']]),a.baseline_m,a.heading_deg,a.front_yaw_deg)
    print('ENU estimated baseline bias [mm]:',1000*err);print('Signed heading error [deg]:',angle)
