"""Illustrative material/roughness sensitivity; homogeneous half-spaces."""
from pathlib import Path
import numpy as np,pandas as pd
R=Path(__file__).resolve().parents[1];D=R/'data';eps0=8.8541878128e-12
def main():
    rows=[];summary=[]
    for name,er,sigma in [('Dry soil proxy',4,.002),('Moist soil proxy',16,.045),('Concrete proxy',6,.02),('Freshwater proxy',78,.01),('Seawater proxy',72,4.)]:
        for f in [1.50,1.57542,1.65]:
            lam=299792458/(f*1e9);ep=er-1j*sigma/(2*np.pi*f*1e9*eps0);e=np.arange(5,86);s=np.sin(np.deg2rad(e));q=np.sqrt(ep-1+s*s)
            rs=(s-q)/(s+q);rp=(ep*s-q)/(ep*s+q)
            for rough in [0,.005,.02,.05]:
                loss=np.exp(-2*(2*np.pi*rough*s/lam)**2)
                for el,i in zip(e,range(len(e))):
                    rows.append([name,er,sigma,f,rough,el,rs[i].real,rs[i].imag,rp[i].real,rp[i].imag,loss[i],loss[i]**2*(abs(rs[i])**2+abs(rp[i])**2)/2])
                for h in [.2,.6,1.2,2.4]:
                    for att in [0,6,12]:
                        # Linear TE receive channel. Direct voltage normalized to one.
                        # .35*cos(e) models reflected-direction receive field relative to direct.
                        ratio=.35*np.cos(np.deg2rad(e))*loss*rs*10**(-att/20)
                        echo=lam*1000/(2*np.pi)*np.angle(1+ratio*np.exp(-1j*4*np.pi*h*s/lam))
                        summary.append([name,f,rough,h,att,np.sqrt(np.mean(echo*echo)),abs(echo).max()])
    pd.DataFrame(rows,columns=['material','er','conductivity_Sm','GHz','rms_roughness_m','el_deg','rs_re','rs_im','rp_re','rp_im','coherent_voltage_factor','circular_incident_total_reflected_power']).to_csv(D/'surface-response.csv.gz',index=False)
    pd.DataFrame(summary,columns=['material','GHz','rms_roughness_m','height_m','rejection_db','TE_rms_mm','TE_peak_mm']).to_csv(D/'single-ray-material-cases.csv',index=False)
if __name__=='__main__':main()
