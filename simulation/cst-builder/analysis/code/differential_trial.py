"""Paired synthetic trials. Hypothetical parameters; no electromagnetic solver."""
import csv
from pathlib import Path
import numpy as np
from experiments import U,L,heading,wrap
DIR=Path(__file__).resolve().parents[1]/"data"
def simulate():
    rng=np.random.default_rng(1031)
    result={k:[] for k in ["ideal","offset","offset_pcv","with_echo","smaller_echo","calibrated"]}
    for _ in range(2000):
        n=8; az=rng.uniform(0,360,n)
        el=np.rad2deg(np.arcsin(rng.uniform(np.sin(np.deg2rad(12)),np.sin(np.deg2rad(82)),n)))
        u=U(az,el)
        q=int(np.argmax(el));D=np.delete(np.eye(n)-np.eye(n)[q],q,axis=0)
        H=-D@u
        T=np.linalg.solve(np.linalg.cholesky(D@D.T),np.eye(n-1))
        K=np.linalg.pinv(T@H)@T
        psi=rng.uniform(0,360);b=U(psi,0)
        # rightward cross-track displacement in ENU for this heading
        dp=.003*U(psi+90,0)
        offset=-u@dp
        local=np.deg2rad(az-psi)
        pcv=.002*(np.cos(4*(local-np.deg2rad(30)))-np.cos(4*local))*np.cos(np.deg2rad(el))**2
        noise=rng.normal(0,.0015,n)
        # Same unknown reflector phases across the paired counterfactuals
        refl=rng.uniform(-np.pi,np.pi,n)
        echo=lambda r:L/(2*np.pi)*np.angle(1+r*np.exp(1j*refl))
        vectors=[noise,noise+offset,noise+offset+pcv,noise+offset+pcv+echo(.20),
                 noise+offset+pcv+echo(.05),noise+echo(.05)]
        for name,v in zip(result,vectors):
            result[name].append(wrap(heading(b+K@D@v)-psi))
    with (DIR/"paired-heading.csv").open("w",newline="") as f:
        w=csv.writer(f);w.writerow(result);w.writerows(zip(*result.values()))
    with (DIR/"paired-summary.csv").open("w",newline="") as f:
        w=csv.writer(f);w.writerow(["case","bias_deg","sd_deg","rms_deg","p95_abs_deg"])
        for k,v in result.items():
            v=np.array(v);w.writerow([k,v.mean(),v.std(ddof=1),np.sqrt(np.mean(v*v)),np.quantile(abs(v),.95)])
if __name__=="__main__":simulate()
