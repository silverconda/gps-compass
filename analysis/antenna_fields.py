"""Combine two or four separately excited ports from a common-grid field export.
Input CSV schema and sign calibration are documented in START-HERE.md."""
import argparse
import csv
from pathlib import Path
import numpy as np

def process(source,destination,phases,sign):
    data=np.genfromtxt(source,delimiter=',',names=True,ndmin=1)
    ports=len(phases)
    if ports not in (2,4):raise ValueError('Supply two or four phases in physical port order')
    required=['freq_ghz','az_deg','el_deg','ref_re','ref_im']
    required += [f'{sense}{i}_{part}' for sense in ['r','l'] for i in range(1,ports+1) for part in ['re','im']]
    missing=set(required)-set(data.dtype.names or [])
    if missing: raise ValueError(f'Missing columns: {sorted(missing)}')
    if not all(np.isfinite(data[k]).all() for k in required):raise ValueError('Nonfinite input')
    weights=np.exp(1j*np.deg2rad(phases))/np.sqrt(ports)
    freqs=np.unique(data['freq_ghz']); grid=None; maps=[]; fields=[]
    for f in freqs:
        t=data[data['freq_ghz']==f]
        t=t[np.lexsort((t['az_deg']%360,t['el_deg']))]
        az=t['az_deg']%360; el=t['el_deg']; azs=np.unique(az); els=np.unique(el)
        shape=len(els),len(azs); coords=np.column_stack((az,el))
        if len(t)!=np.prod(shape) or len(np.unique(coords,axis=0))!=len(t):
            raise ValueError('Supply a rectangular grid of unique sky directions')
        if any(len(axis)<2 or not np.allclose(np.diff(axis),np.diff(axis)[0]) for axis in [els,azs]):
            raise ValueError('Need regularly spaced elevations and azimuths')
        if el.min()<0 or el.max()>=90 or f<=0:raise ValueError('Use positive frequency and sky elevations below 90 degrees')
        if grid is not None and not np.array_equal(coords,grid):raise ValueError('All frequency grids must match')
        grid=coords
        def component(sense):
            embedded=np.column_stack([t[f'{sense}{i}_re']+1j*t[f'{sense}{i}_im'] for i in range(1,ports+1)])
            return embedded@weights
        r,l=component('r'),component('l');ref=t['ref_re']+1j*t['ref_im']
        for z in [r,ref]:
            if abs(z).max()==0 or abs(z).min()<1e-4*abs(z).max():raise ValueError('Null in phase-fitting sector')
        z=r*np.conj(ref)/abs(ref)
        raw=np.angle(z).reshape(shape)
        phase=np.unwrap(np.unwrap(raw,axis=1),axis=0)
        alternate=np.unwrap(np.unwrap(raw,axis=0),axis=1)
        if not np.allclose(phase,alternate):raise ValueError('Ambiguous angular unwrap; inspect grid and reference')
        q=sign*phase.ravel()*299792458/(2*np.pi*f*1e9)*1000
        maps.append(q);fields.append(z)
        # Axial ratio is independent of sense. Positive discrimination indicates RHCP dominance.
        with np.errstate(divide='ignore',invalid='ignore'):
            ar=20*np.log10((abs(r)+abs(l))/abs(abs(r)-abs(l)))
            discrimination=20*np.log10(abs(r)/abs(l))
        tag=f'{f:.8f}'.rstrip('0')
        np.savetxt(destination/f'pattern-{tag}.csv',np.column_stack([coords,abs(r),abs(l),ar,discrimination,q]),delimiter=',',header='az_deg,el_deg,r_abs,l_abs,ar_db,r_over_l_db,range_mm',comments='')
    idx=np.flatnonzero(np.isclose(freqs,1.57542,rtol=0,atol=1e-8))
    if len(idx)!=1:raise ValueError('Include exactly one L1 monitor')
    q=maps[idx[0]];a,e=np.deg2rad(grid.T)
    X=np.column_stack([np.ones(len(a)),-np.cos(e)*np.sin(a),-np.cos(e)*np.cos(a),-np.sin(e)])
    sw=np.sqrt(np.cos(e));b,_,rank,_=np.linalg.lstsq(X*sw[:,None],q*sw,rcond=None)
    if rank!=4:raise ValueError('Phase center unobservable on this grid')
    residual=q-X@b
    np.savetxt(destination/'L1-map.csv',np.column_stack([grid,q,residual]),delimiter=',',header='az_deg,el_deg,range_mm,pcv_mm',comments='')
    (destination/'fit.txt').write_text(f'[constant,east,north,up] mm = {b}\nweighted RMS PCV = {np.sqrt(np.average(residual**2,weights=sw**2)):.6f} mm\n')
    if len(freqs)>=3 and 0<idx[0]<len(freqs)-1:
        phase=np.unwrap(np.angle(fields),axis=0)
        delay=-np.gradient(phase,2*np.pi*freqs*1e9,axis=0,edge_order=2)[idx[0]]*1e9
        np.savetxt(destination/'L1-relative-delay.csv',np.column_stack([grid,delay]),delimiter=',',header='az_deg,el_deg,reference_relative_group_delay_ns',comments='')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('destination',type=Path)
    p.add_argument('--phases',nargs='+',type=float,required=True);p.add_argument('--sign',type=int,choices=[-1,1],required=True)
    args=p.parse_args();args.destination.mkdir(parents=True,exist_ok=False)
    process(args.source,args.destination,args.phases,args.sign)
