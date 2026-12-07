"""Nominal six-plane circular Walker-style constellation, no broadcast ephemerides."""
from pathlib import Path
import numpy as np,pandas as pd
root=Path(__file__).resolve().parents[1];L=299792458/1575420000;sidereal=86164.09
def main():
    t=np.arange(0,86400,120);plane=np.repeat(np.arange(6),4);slot=np.tile(np.arange(4),6)
    # Synthetic phasing; ECEF axes coincide with ECI at t=0.
    an=2*np.pi*(2*t[:,None]/sidereal+slot/4+plane/24);ra=2*np.pi*plane/6-2*np.pi*t[:,None]/sidereal
    inc=np.deg2rad(55);rad=26560.
    xyz=rad*np.stack([np.cos(ra)*np.cos(an)-np.sin(ra)*np.sin(an)*np.cos(inc),np.sin(ra)*np.cos(an)+np.cos(ra)*np.sin(an)*np.cos(inc),np.sin(an)*np.sin(inc)],axis=-1)
    rows=[];directions=[];rng=np.random.default_rng(3307)
    for site,lat,lon in [('Bogota',4.71,-74.07),('Midlatitude',45.,-74.07),('High latitude',65.,-74.07)]:
        lat,lon=np.deg2rad([lat,lon]);E=np.array([-np.sin(lon),np.cos(lon),0]);N=np.array([-np.sin(lat)*np.cos(lon),-np.sin(lat)*np.sin(lon),np.cos(lat)]);U=np.cross(E,N)
        xyz0=xyz-6371*U;u=xyz0/np.linalg.norm(xyz0,axis=-1)[:,:,None]@np.stack([E,N,U]).T
        az=np.arctan2(u[:,:,0],u[:,:,1]);el=np.arcsin(u[:,:,2]);noise=rng.normal(0,.0018,az.shape)
        for j in range(len(t)):
            for s in np.flatnonzero(el[j]>0):directions.append((site,t[j],s,np.rad2deg(az[j,s])%360,np.rad2deg(el[j,s])))
        for mask in [10,20,30]:
            for scene in ['open','facade']:
                use=el>=np.deg2rad(mask)
                if scene=='facade':use&=~((abs(np.angle(np.exp(1j*(az-np.pi/2))))<np.deg2rad(55))&(el<np.deg2rad(60)))
                cnt=use.sum(axis=1);A=-(u-(u*use[:,:,None]).sum(1)[:,None,:]/cnt.clip(1)[:,None,None])*use[:,:,None]
                sv=np.linalg.svd(A,compute_uv=False);K=np.linalg.pinv(A);ok=(cnt>=5)&(sv[:,0]<50*sv[:,-1])
                for att in [0,12]:
                    g=(.12 if scene=='open' else .20)*np.cos(el)*10**(-att/20);echo=lambda h:g*np.exp(1j*(4*np.pi*h*np.sin(el)/L+np.pi))
                    # north-facing static baseline, front-only scatter at side of platform.
                    wall=.22*np.maximum(u[:,:,0],0)*np.exp(1j*4*np.pi*3*u[:,:,0]/L) if scene=='facade' else 0
                    eta=noise-.003*u[:,:,0]+L/(2*np.pi)*(np.angle(1+echo(1.235)+wall)-np.angle(1+echo(1.2)))
                    db=(K@eta[:,:,None])[:,:,0];err=np.rad2deg(np.arctan2(db[:,0],1+db[:,1]));err[~ok]=np.nan
                    rows.extend(zip([site]*len(t),[scene]*len(t),[mask]*len(t),[att]*len(t),t,cnt,ok,err))
    pd.DataFrame(rows,columns=['site','scene','mask_deg','ground_atten_db','elapsed_s','visible','accepted','heading_error_deg']).to_csv(root/'data'/'orbital-tracks.csv.gz',index=False)
    pd.DataFrame(directions,columns=['site','elapsed_s','satellite_idx','az_deg','el_deg']).to_csv(root/'data'/'orbital-sky.csv.gz',index=False)
if __name__=='__main__':main()
