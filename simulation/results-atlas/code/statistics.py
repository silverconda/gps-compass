from pathlib import Path
import pandas as pd,numpy as np
D=Path(__file__).resolve().parents[1]/'data'
def main():
    cases=pd.read_csv(D/'heading-cases.csv');raw=np.load(D/'epoch-errors.npz')['error_deg']
    df=cases.query('baseline_m==1 and pitch_deg==0 and mask_deg==10 and pco_mm==3')
    rows=[];rng=np.random.default_rng(197)
    for scene,g in df.groupby('scene',sort=False):
        for label,at1,cal1,at2,cal2 in [('ground rejection',0,0,12,0),('phase calibration',12,0,12,1)]:
            pick=lambda at,cal:raw[int(g.query('ground_atten_db==@at and calibrated==@cal')['case'].iloc[0])].astype(float)
            a,b=pick(at1,cal1),pick(at2,cal2);ok=np.isfinite(a)&np.isfinite(b);a=a[ok];b=b[ok]
            ids=rng.integers(0,len(a),(2000,len(a)));rms=lambda v,axis:np.sqrt(np.mean(v*v,axis=axis))
            change=rms(a[ids],1)-rms(b[ids],1)
            rows.append([scene,label,len(a),rms(a,0),rms(b,0),rms(a,0)-rms(b,0),*np.quantile(change,[.025,.975])])
    out=pd.DataFrame(rows,columns=['scene','comparison','N','before','after','improvement_deg','lo95','hi95']);out.to_csv(D/'paired-intervals.csv',index=False)
    assert np.allclose(np.sqrt(np.nanmean(raw.astype(float)**2,axis=1)),cases.rms_deg,rtol=1e-6)
if __name__=='__main__':main()
