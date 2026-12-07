"""Paired analytic ray + fixed-integer ENU heading experiments."""
from pathlib import Path
import itertools,json
import numpy as np,pandas as pd
ROOT=Path(__file__).resolve().parents[1];D=ROOT/'data';lam=299792458/1575420000
# ground voltage, vertical wall voltage, local scatterer voltage, height m, wall range m,
# facade azimuth normal, blocked sector half-angle, blockage ceiling deg, per-end zenith noise mm
SCENES={
'Open field':(.02,0,0,1.2,5,90,0,0,1),
'Metal roof':(.34,.03,0,1.0,6,80,0,0,1.2),
'Over water':(.46,0,.02,1.8,5,0,0,0,1.4),
'Beside facade':(.10,.29,0,1.3,4,90,55,60,1.6),
'Street canyon':(.12,.36,.12,1.4,3,90,62,66,2.0),
'Mast by front':(.10,.02,.30,1.2,2,45,16,55,1.5)}
N=384;S=14;seed=482019
def main():
    rng=np.random.default_rng(seed)
    az=rng.uniform(-np.pi,np.pi,(N,S));se=rng.uniform(np.sin(np.deg2rad(5)),np.sin(np.deg2rad(85)),(N,S))
    el=np.arcsin(se);ce=np.cos(el);ua=np.stack([ce*np.sin(az),ce*np.cos(az),se],axis=2)
    yaw=rng.uniform(-np.pi,np.pi,N);nose=np.stack([np.sin(yaw),np.cos(yaw),np.zeros(N)],axis=1);right=np.stack([np.cos(yaw),-np.sin(yaw),np.zeros(N)],axis=1)
    n1=rng.normal(size=(N,S));n2=rng.normal(size=(N,S));local=rng.uniform(-np.pi,np.pi,(N,S));groundphase=rng.uniform(-.2,.2,(N,1))
    cols=[];raw=[];skyrows=[];diag=[]; sample=[]
    for scene,(g,w,l,h,dist,normal,block,ceil,noise) in SCENES.items():
        diff=np.angle(np.exp(1j*(az-np.deg2rad(normal))));vis=~((abs(np.rad2deg(diff))<block)&(np.rad2deg(el)<ceil))
        if scene=='Street canyon':vis&=~((abs(np.rad2deg(diff))>180-block)&(np.rad2deg(el)<ceil))
        along=ce*np.cos(diff);wallvis=np.maximum(along,0)
        for mask in [10,20,30]:
            use=vis&(np.rad2deg(el)>=mask)
            count=use.sum(axis=1);mu=(ua*use[:,:,None]).sum(axis=1)/count.clip(1)[:,None]
            A=-(ua-mu[:,None,:])*use[:,:,None]
            K=np.linalg.pinv(A);sv=np.linalg.svd(A,compute_uv=False)
            cond=np.divide(sv[:,0],sv[:,-1],out=np.full(N,np.inf),where=sv[:,-1]>1e-12)
            ok=(count>=5)&(cond<50)
            skyrows.extend(zip([scene]*N,[mask]*N,range(N),count,cond,ok))
            for B,pitch in itertools.product([.35,.7,1,2],[0,10,30]):
                p=np.deg2rad(pitch);Bh=B*np.cos(p);bh=nose*Bh;bh[:,2]=B*np.sin(p)
                # A near/far pair above a horizontal plane, a vertical wall and a local reflector.
                dWall=Bh*np.cos(yaw-np.deg2rad(normal))[:,None]
                phiw=4*np.pi/lam*dist*along+.6
                W0=w*wallvis*np.exp(1j*phiw)
                W1=w*wallvis*np.exp(1j*(phiw+4*np.pi/lam*dWall*along))
                L0=.16*l*np.exp(1j*(local+.4));L1=l*np.exp(1j*local)
                pg=4*np.pi/lam*h*se+np.pi+groundphase
                G0=g*ce*np.exp(1j*pg)
                G1=g*ce*np.exp(1j*(pg+4*np.pi/lam*(B*np.sin(p)+.035)*se))
                # 35 mm front-side difference in effective local reflector height, not ARP height.
                noise_sd=noise*.001/np.sqrt(np.maximum(se,.12))
                eta_noise=(n2-n1)*noise_sd
                # Tilted body axes in navigation coordinates, identical alignment except front yaw 20 deg.
                fw=nose*np.cos(p);fw[:,2]=np.sin(p)
                up=-nose*np.sin(p);up[:,2]=np.cos(p)
                u_right=(ua*right[:,None]).sum(-1);u_forward=(ua*fw[:,None]).sum(-1);u_up=(ua*up[:,None]).sum(-1)
                a_body=np.arctan2(u_right,u_forward)
                pcv=.002*(1-u_up*u_up)*(np.cos(4*(a_body-np.deg2rad(20)))-np.cos(4*a_body))
                for att in [0,6,12]:
                    t=10**(-att/20)
                    refl=lam/(2*np.pi)*(np.angle(1+t*G1+W1+L1)-np.angle(1+t*G0+W0+L0))
                    for off,cal in itertools.product([0,1,3],[0,1]):
                        eta=eta_noise+refl+(1-cal)*(pcv-off*.001*u_right)
                        delta=(K@eta[:,:,None])[:,:,0]
                        b=bh+delta
                        err=np.rad2deg(np.angle(np.exp(1j*(np.arctan2(b[:,0],b[:,1])-yaw))))
                        err[~ok]=np.nan;y=err[ok];cid=len(cols)
                        cols.append([cid,scene,mask,B,pitch,att,off,cal,len(y),len(y)/N,y.mean(),np.sqrt(np.mean(y*y)),np.quantile(abs(y),.95),np.mean(abs(y)>.25)])
                        raw.append(err.astype('float32'))
                        if mask==10 and pitch==0 and B==1 and off==3 and att in [0,12] and cal==0:
                            for j in range(min(100,N)):
                                sample.append([cid,j,np.rad2deg(yaw[j]),count[j],err[j]])
    names=['case','scene','mask_deg','baseline_m','pitch_deg','ground_atten_db','pco_mm','calibrated','usable_skies','geometry_availability','bias_deg','rms_deg','p95_abs_deg','fraction_abs_gt_025deg']
    df=pd.DataFrame(cols,columns=names);df.to_csv(D/'heading-cases.csv',index=False)
    np.savez_compressed(D/'epoch-errors.npz',error_deg=np.array(raw),az_deg=np.rad2deg(az),el_deg=np.rad2deg(el),heading_deg=np.rad2deg(yaw))
    pd.DataFrame(skyrows,columns=['scene','mask_deg','epoch','n_visible','condition','accepted']).to_csv(D/'sky-quality.csv.gz',index=False)
    pd.DataFrame(sample,columns=['case','epoch','heading_deg','n_visible','error_deg']).to_csv(D/'selected-epochs.csv',index=False)
    (D/'scenes.json').write_text(json.dumps(SCENES,indent=2))
    assert len(df)==3888
if __name__=='__main__':main()
