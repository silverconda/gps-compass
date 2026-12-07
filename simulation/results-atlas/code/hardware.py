"""Analytical patch sizing and surrogate feed/phase-center tolerance experiments."""
from pathlib import Path
import itertools
import numpy as np,pandas as pd
R=Path(__file__).resolve().parents[1];D=R/'data';C=299792458.;F=1575420000.;k=2*np.pi*F/C/1000 # rad/mm
def resonance(L,h,er):
    ee=(er+1)/2+(er-1)/2*(1+12*h/L)**-.5
    ext=.412*h*(ee+.3)*(L/h+.264)/((ee-.258)*(L/h+.8))
    return C/(2*np.sqrt(ee)*(L+2*ext))/1e3
def main():
    L,h,er=np.meshgrid(np.arange(470,531)/10,[2.,2.4,2.8,3.2,3.6,4,4.4],np.arange(320,391,5)/100,indexing='ij')
    pd.DataFrame(dict(side_mm=L.ravel(),h_mm=h.ravel(),er=er.ravel(),resonance_MHz=resonance(L,h,er).ravel())).to_csv(D/'patch-sizing.csv',index=False)
    rng=np.random.default_rng(8015);n=256
    phase_err=rng.standard_normal((n,4));amp_err=rng.standard_normal((n,4));displace=rng.standard_normal((n,4,3))
    az,el=np.meshgrid(np.arange(0,360,15),np.arange(10,90,10));a,e=np.deg2rad(az.ravel()),np.deg2rad(el.ravel())
    U=np.stack([np.sin(a)*np.cos(e),np.cos(a)*np.cos(e),np.sin(e)],axis=1)
    X=np.c_[np.ones(len(e)),-U];w=np.cos(e);P=np.linalg.pinv(X*np.sqrt(w[:,None]))*np.sqrt(w)[None,:]
    out=[];maps=[]
    for ports,amp,ph,s in itertools.product([2,4],[0,.25,.75,1.5],[0,2,5,10],[0,2,6]):
        # Each nominal arm samples one of the two orthogonal modes. After nominal
        # quadrature/direction signs, co-polar arm weights align at zenith.
        g=10**(amp*amp_err[:,:ports]/20)*np.exp(1j*np.deg2rad(ph*phase_err[:,:ports]))
        transfer=g[:,:,None]*np.exp(1j*k*s*(displace[:,:ports]@U.T))
        x=transfer[:,::2,:].mean(axis=1);y=transfer[:,1::2,:].mean(axis=1)
        # Basis-corrected transverse mode projections. Ideal x=y yields co=(1+sin e)/2.
        co=(x+y)*(1+np.sin(e))/4+(x-y)*(np.sin(e)-1)*np.exp(2j*a)/4
        q=-np.angle(co)/k
        beta=q@P.T;res=q-beta@X.T;rms=np.sqrt((res*res)@w/w.sum())
        gbx=g[:,::2].mean(axis=1);gby=g[:,1::2].mean(axis=1)
        cross=abs(gbx-gby);cop=abs(gbx+gby)
        ar=20*np.log10((cop+cross)/np.maximum(abs(cop-cross),1e-12))
        # Zenith AR here is a feed-balance metric; spatial displacements are
        # included in phase maps, not in this separate broadside feed-only metric.
        for j in range(n):out.append((ports,amp,ph,s,j,*beta[j],rms[j],abs(res[j]).max(),ar[j]))
        if amp==.75 and ph==5 and s==6:
            maps.append(pd.DataFrame(dict(ports=ports,unit=0,az_deg=az.ravel(),el_deg=el.ravel(),range_mm=q[0],pcv_mm=res[0])))
    df=pd.DataFrame(out,columns=['ports','amp_sd_db','phase_sd_deg','arm_pco_sd_mm','unit','constant_mm','east_mm','north_mm','up_mm','pcv_rms_mm','pcv_peak_mm','feed_ar_db'])
    df.to_csv(D/'feed-tolerances.csv.gz',index=False)
    pd.concat(maps).to_csv(D/'feed-maps.csv',index=False)
    assert df.query('amp_sd_db==0 and phase_sd_deg==0 and arm_pco_sd_mm==0').pcv_rms_mm.max()<1e-10
if __name__=='__main__':main()
