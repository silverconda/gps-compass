"""Feed trim sensitivity on constructed angular fields; no physical antenna solve."""
import csv
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from experiments import U,L
r=Path(__file__).resolve().parents[1]; k=2*np.pi/L
def sky(a,e):
    a,e=np.meshgrid(a,e);a=a.ravel();e=e.ravel()
    X=np.column_stack([np.ones(len(a)),-U(a,e)])
    w=np.cos(np.deg2rad(e));sw=w**.5
    ideal=np.exp(-1j*k*(X@np.array([.007,.003,-.002,.006])))
    # Four unequal directional amplitudes sum to one. Harmonics describe a toy basis.
    shapes=np.column_stack([np.cos((m+2)*np.deg2rad(a))*np.cos(np.deg2rad(e))**2 for m in range(3)])
    g=np.column_stack([.25-.07*shapes.sum(axis=1),.25+.07*shapes])
    return X,sw,ideal[:,None]*g
def calc(grid,delta):
    X,sw,F=grid;F=F*np.exp(1j*np.r_[0,delta])[None,:];s=F.sum(axis=1)
    # Fixed range convention and phases comfortably inside principal interval.
    y=-1000*np.angle(s)/k
    J=-1000/k*(F[:,1:]/s[:,None]).real
    project=lambda q:q-X@np.linalg.lstsq(sw[:,None]*X,q*sw[:,None],rcond=None)[0]
    v=project(y[:,None])[:,0];jac=project(J);rms=np.linalg.norm(sw*v)/np.linalg.norm(sw)
    return v,jac,rms,abs(s).min()
def main():
    train=sky(np.arange(0,360,15),np.arange(10,85,10))
    test=sky(np.arange(7.5,360,15),np.arange(15,86,10))
    err=np.deg2rad([9.,-6.,4.]);trim=np.zeros(3); hist=[]
    for it in range(5):
        v,J,rms,level=calc(train,err+trim)
        hist.append([it,*np.rad2deg(trim),rms,calc(test,err+trim)[2],level])
        sw=train[1];step=np.linalg.lstsq(sw[:,None]*J,-sw*v,rcond=None)[0]
        trim+=np.clip(step,-np.deg2rad(4),np.deg2rad(4))
    with (r/'data'/'trim-trial.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['step','trim2_deg','trim3_deg','trim4_deg','train_rms_mm','test_rms_mm','min_amp']);w.writerows(hist)
    fig,ax=plt.subplots(figsize=(6.4,3.5));v=np.array(hist)
    ax.plot(v[:,0],v[:,4],'o-',label='training grid');ax.plot(v[:,0],v[:,5],'s--',label='offset grid')
    ax.set(xlabel='Bounded trim step',ylabel='RMS residual (mm)',xticks=v[:,0]);ax.legend();ax.grid(alpha=.2);fig.tight_layout()
    fig.savefig(r/'figures'/'trim.png',dpi=160);plt.close(fig)
    assert hist[-1][5]<1e-8
if __name__=='__main__':main()
