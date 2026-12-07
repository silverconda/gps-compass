"""Generate a small synthetic set of already basis-corrected port export examples."""
from pathlib import Path
import sys
import numpy as np
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/'analysis'))
from antenna_fields import process
from heading_from_maps import trial
def main():
    import tempfile
    a,e=np.meshgrid(np.arange(0,360,10.),np.arange(10,85,5.));a=a.ravel();e=e.ravel()
    sky=np.genfromtxt(root/'examples'/'sky.csv',delimiter=',',skip_header=1)
    with tempfile.TemporaryDirectory() as tmp:
        dest=Path(tmp)
        for label,dx,ports in [('rear',0,2),('front',3,4)]:
            q=-dx*.001*np.cos(np.deg2rad(e))*np.sin(np.deg2rad(a))
            rows=[]
            for f in [1.57442,1.57542,1.57642]:
                z=np.exp(-1j*2*np.pi*f*1e9*(q/299792458+2e-9))
                cols=[np.full(len(q),f),a,e,np.ones(len(q)),np.zeros(len(q))]
                keys=['freq_ghz','az_deg','el_deg','ref_re','ref_im']
                for sense,scale in [('r',1),('l',.05)]:
                    for i in range(ports):
                        v=scale*z*np.exp(-1j*i*np.pi/2)/np.sqrt(ports)
                        cols.extend([v.real,v.imag]);keys.extend([f'{sense}{i+1}_re',f'{sense}{i+1}_im'])
                rows.append(np.column_stack(cols))
            src=dest/(label+'.csv');np.savetxt(src,np.vstack(rows),delimiter=',',header=','.join(keys),comments='')
            out=dest/label;out.mkdir();process(src,out,np.arange(ports)*90,-1)
            outdelay=np.genfromtxt(out/'L1-relative-delay.csv',delimiter=',',names=True)
            assert np.allclose(outdelay['reference_relative_group_delay_ns'],2+q/299792458*1e9,atol=1e-8)
        rear=dest/'rear/L1-map.csv';front=dest/'front/L1-map.csv'
        _,err=trial(rear,front,sky,1,0,0)
        assert abs(err-np.degrees(np.arctan(.003)))<.001
        assert abs(trial(front,front,sky,1,0,0)[1])<1e-10
        print(f'Translation check: {err:.6f} deg, 3 mm transverse on 1 m. Delay and cancellation checks passed.')
if __name__=='__main__':main()
