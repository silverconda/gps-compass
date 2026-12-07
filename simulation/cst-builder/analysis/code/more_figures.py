"""Additional geometry and signed-error illustrations derived from the study data."""
from pathlib import Path
import numpy as np, matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch,Arc
R=Path(__file__).resolve().parents[1]
def save(fig,key):fig.tight_layout();fig.savefig(R/"figures"/(key+".png"),dpi=180);plt.close(fig)
fig,a=plt.subplots(figsize=(5.6,3.5));a.set_aspect("equal")
a.plot([0,0],[0,1],lw=3,label="mechanical baseline");a.plot([0,.13],[0,1],lw=2,label="electrical baseline")
a.annotate("front reference",(0,1),(-.65,.94),arrowprops=dict(arrowstyle="->"))
a.annotate("front phase center",(.13,1),(.35,.85),arrowprops=dict(arrowstyle="->"))
a.plot([0,.13],[1,1],'k:');a.scatter([0,0,.13],[0,1,1]);a.text(.05,-.07,"rear reference and phase center")
a.set(xlim=(-.7,1.18),ylim=(-.15,1.14),xlabel="East",ylabel="North",xticks=[],yticks=[]);a.legend(loc='center right',fontsize=8)
save(fig,"baseline")
fig,a=plt.subplots(figsize=(6.6,3.6));a.plot([-2,2],[0,0],color="#403b32",lw=3)
a.scatter([1],[.9]);a.text(1.07,.89,"antenna");a.plot([1,1],[0,.9],"k:");a.text(1.05,.41,"height h")
for start,end,color in [((-1,2.34),(1,.9),'#306881'),((-2,1.26),(-.25,0),'#b75b26'),((-.25,0),(1,.9),'#b75b26')]:
    a.add_patch(FancyArrowPatch(start,end,arrowstyle='-|>',mutation_scale=12,lw=2,color=color))
a.text(-1.35,1.85,"direct ray");a.text(-1.75,.58,"reflected path");a.text(.1,-.2,"reflecting surface");a.set(xlim=(-2.1,2),ylim=(-.3,2.45),aspect='equal');a.axis('off');save(fig,"rays")
data=np.genfromtxt(R/'data'/'calibration-grid.csv',delimiter=',',names=True)
fig,a=plt.subplots(figsize=(6.4,3.5));v=data['fitted_residual_mm'].reshape(15,36)
im=a.pcolormesh(np.arange(0,360,10),np.arange(10,85,5),v,shading='nearest',cmap='RdBu_r',vmin=-2,vmax=2);a.set(xlabel='Antenna azimuth (deg)',ylabel='Elevation (deg)');fig.colorbar(im,ax=a,label='Residual (mm)');save(fig,"map")
dat=np.genfromtxt(R/'data'/'paired-heading.csv',delimiter=',',names=True)
fig,a=plt.subplots(figsize=(6.4,3.55));edges=np.linspace(-.9,1,70)
for name in ['with_echo','smaller_echo','calibrated']:
 a.hist(dat[name],bins=edges,histtype='step',lw=1.8,label=name.replace('_',' '))
a.set(xlabel='Signed heading error (deg)',ylabel='Number of trials per bin');a.legend(fontsize=9);save(fig,'paired')
