"""Rebuild all numerical plates and CSVs. Python 3, numpy, matplotlib.
The geometry and antenna-pattern inputs are pedagogical models, not CST fields."""
from pathlib import Path
import csv
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
root=Path(__file__).resolve().parents[1]
for sub in ("data","figures"): (root/sub).mkdir(exist_ok=True)
L=299792458/1575420000
def plate(key,x,ys,xunit,yunit):
    fig,ax=plt.subplots(figsize=(6.6,3.55),layout="constrained")
    x=np.array(x); table={"x":x}
    for name,y in ys.items():
        y=np.broadcast_to(y,x.shape)
        table[name]=y
        ax.plot(x,y,label=name,lw=2)
    ax.set_xlabel(xunit); ax.set_ylabel(yunit)
    ax.grid(alpha=.25); ax.legend(fontsize=8,frameon=False)
    fig.savefig(root/"figures"/(key+".png"),dpi=160);plt.close(fig)
    with (root/"data"/(key+".csv")).open("w",newline="") as f:
        w=csv.writer(f);w.writerow(table);w.writerows(zip(*table.values()))
def U(a,e):
    a,e=np.broadcast_arrays(np.deg2rad(a),np.deg2rad(e))
    return np.stack([np.sin(a)*np.cos(e),np.cos(a)*np.cos(e),np.sin(e)],axis=-1)
def ar(a,d):
    v=1+a*a;D=np.sqrt((1-a*a)**2+4*a*a*np.cos(np.deg2rad(d))**2)
    return 10*np.log10((v+D)/(v-D))
def patch(side,er,h):
    ee=(er+1)/2+(er-1)/2/(1+12*h/side)**.5
    dl=.412*h*(ee+.3)*(side/h+.264)/((ee-.258)*(side/h+.8))
    return 299792458/(2*np.sqrt(ee)*(side+2*dl)*.001)/1e9
def heading(b):return np.rad2deg(np.arctan2(b[...,0],b[...,1]))
def wrap(d): return (d+180)%360-180
def run():
    x=np.linspace(0,360,181)
    plate("carrier",x,{"unwrapped range":1000*L*x/360,"principal range":1000*L*wrap(x)/360},"Carrier phase (deg)","Equivalent path (mm)")
    x=np.linspace(0,90,91);plate("projection",x,{"east satellite":-3*np.cos(np.deg2rad(x)),"west satellite":3*np.cos(np.deg2rad(x)),"vertical offset only":-3*np.sin(np.deg2rad(x))},"Elevation (deg)","Range bias (mm)")
    x=np.linspace(47,53,121);plate("patch",x,{f"relative permittivity {e}":patch(x,e,3.2) for e in [3.45,3.55,3.65]},"Square side (mm)","Estimated modal frequency (GHz)")
    x=np.linspace(60,120,121);plate("ellipse",x,{f"imbalance {d} dB":ar(10**(d/20),x) for d in [0,1,2]},"Relative phase (deg)","Axial ratio (dB)")
    x=np.linspace(0,40,81);rad=np.deg2rad(x);plate("feederror",x,{"desired mode":abs((3+np.exp(1j*rad))/4)**2,"one other mode":abs((np.exp(1j*rad)-1)/4)**2},"One feed phase error (deg)","Squared mode coefficient")
    x=np.linspace(-30,30,151);plate("delay",x,{f"Q = {q}":1e9*(2*q/(2*np.pi*1575420000))/(1+(2*q*x/1575.42)**2) for q in [15,30,60]},"Frequency offset from L1 (MHz)","Model group delay (ns)")
    x=np.linspace(35,60,126);plate("stub",x,{f"{f} GHz":np.cos(2*np.pi*f*1e9*x*.001/299792458) for f in [1.50,1.57542,1.65]},"Air groove depth (mm)","Normalized cos(beta d)")
    x=np.linspace(-180,180,361);plate("echo",x,{f"echo voltage {r}":L*1000/(2*np.pi)*np.angle(1+r*np.exp(1j*np.deg2rad(x))) for r in [.05,.1,.2]},"Relative path phase (deg)","Carrier range bias (mm)")
    x=np.linspace(5,85,321);plate("height",x,{f"height {h} m":L*1000/(2*np.pi)*np.angle(1+.15*np.exp(1j*(4*np.pi*h/L*np.sin(np.deg2rad(x))+np.pi))) for h in [.25,.75]},"Elevation (deg)","One-reflector bias (mm)")
    x=np.linspace(0,360,181);plate("pcv",x,{f"elevation {e} deg":2*np.cos(4*np.deg2rad(x))*np.cos(np.deg2rad(e))**2 for e in [15,45,75]},"Antenna azimuth (deg)","Imposed residual (mm)")
    x=np.arange(5,80,1);cond=[];sig=[]
    for el in x:
        a,e=np.meshgrid(np.arange(0,360,15),np.linspace(el,85,8))
        X=np.column_stack([np.ones(a.size),-U(a.ravel(),e.ravel())])
        cond.append(np.linalg.cond(X))
        sig.append(np.sqrt(np.linalg.inv(X.T@X)[3,3]))
    plate("vertical",x,{"unit-noise vertical uncertainty":sig},"Minimum elevation (deg)","Vertical standard error (mm; 1 mm input)")
    x=np.linspace(-10,10,101);plate("heading",x,{f"{b} m baseline":np.rad2deg(np.arctan2(x/1000,b)) for b in [.5,1,2]},"Transverse offset difference (mm)","Signed heading error (deg)")
    x=np.arange(0,361,2);v=lambda a:2*np.cos(4*np.deg2rad(a))+.8*np.sin(np.deg2rad(a))
    plate("rotation",x,{f"mount rotation {r} deg":v(x-r)-v(x) for r in [0,15,45,90]},"Satellite azimuth (deg)","Antenna B minus A (mm)")
    # Common reference induces correlated double differences; whiten with Cholesky.
    az=np.array([0,40,100,160,220,280,325]);el=np.array([75,25,52,18,41,32,64])
    u=U(az,el); H=-(u[1:]-u[0]); D=np.column_stack([-np.ones(6),np.eye(6)])
    C=D@D.T; T=np.linalg.solve(np.linalg.cholesky(C),np.eye(6))
    K=np.linalg.pinv(T@H)@T; b=np.array([.6,.8,0])
    x=np.linspace(-6,6,121); ys={}
    for j in [1,2,4]:
        obs=np.zeros((len(x),7));obs[:,j]=x/1000
        ys[f"satellite {j}"]=wrap(heading(b+(obs@D.T)@K.T)-heading(b))
    plate("geometry",x,ys,"One satellite single-difference bias (mm)","Heading error (deg)")
    rng=np.random.default_rng(20261206);noise=rng.normal(size=(12000,7))*.002
    sigma=[]
    x=np.array([.25,.5,.75,1,1.25,1.5,2,2.5,3])
    for B in x:
        est=B*b+(noise@D.T)@K.T
        sigma.append(np.std(wrap(heading(est)-heading(b)),ddof=1))
    g=np.array([.8,-.6,0]);theory=np.rad2deg(.002*np.sqrt(g@K@C@K.T@g))/x
    plate("montecarlo",x,{"12,000 synthetic epochs":sigma,"linear covariance prediction":theory},"Horizontal baseline (m)","Heading standard deviation (deg)")
    x=np.linspace(0,1,101);plate("correlation",x,{f"per antenna {s} mm":s*np.sqrt(2*(1-x)) for s in [1,2,4]},"Correlation between two antenna errors","Differential standard deviation (mm)")
    x=np.linspace(-12,12,97);plate("echoatten",x,{f"initial r = {r}":1000*L*np.arcsin(r*10**(x/20))/(2*np.pi) for r in [.05,.1,.2]},"Change in reflected-direction power gain (dB)","Worst one-ray carrier bias (mm)")
    x=np.linspace(0,1,101);plate("tilt",x,{f"pitch {d} deg":np.rad2deg(np.arctan2(x/1000,np.cos(np.deg2rad(d)))) for d in [0,45,75]},"Transverse error (mm)","Heading error for 1 m sloping baseline (deg)")
    # Recover a known synthetic phase-center offset using a full sky grid.
    a,e=np.meshgrid(np.arange(0,360,10),np.arange(10,85,5)); a=a.ravel();e=e.ravel()
    X=np.column_stack([np.ones(len(a)),-U(a,e)])
    truth=np.array([7,3,-2,6]);shape=2*np.cos(4*np.deg2rad(a))*np.cos(np.deg2rad(e))**2
    q=X@truth+shape; w=np.cos(np.deg2rad(e)); sw=np.sqrt(w)
    fit=np.linalg.lstsq(X*sw[:,None],q*sw,rcond=None)[0];res=q-X@fit
    assert np.allclose(fit,truth)
    np.savetxt(root/"data"/"calibration-grid.csv",np.column_stack([a,e,q,res]),delimiter=",",header="az_deg,el_deg,range_mm,fitted_residual_mm",comments="")
    (root/"data"/"summary.txt").write_text(f"Synthetic calibration [constant,E,N,U] mm: {fit.round(6)}\nWeighted residual RMS mm: {np.sqrt(np.average(res**2,weights=w)):.6f}\nMonte Carlo 1 m standard deviation deg: {sigma[3]:.6f}\nLinear covariance 1 m standard deviation deg: {theory[3]:.6f}\n")
if __name__=="__main__":run()
