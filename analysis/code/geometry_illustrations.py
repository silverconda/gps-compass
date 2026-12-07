from pathlib import Path
FIG=Path(__file__).resolve().parents[1]/"figures"
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as p
import numpy as n
from matplotlib.patches import Circle,Rectangle
fig,(a,b)=p.subplots(1,2,figsize=(9,3.6),gridspec_kw={'width_ratios':[1,1.4]})
for r in [96,94,82,80,68,66,54]:
 a.add_patch(Circle((0,0),r,fill=False,color='#406378',lw=1))
a.add_patch(Rectangle((-25,-25),50,50,color='#e8b767'))
for i,(x,y) in enumerate([(12,0),(0,12),(-12,0),(0,-12)]):
 a.plot(x,y,'k.',ms=4);a.text(x*2.9,y*2.9,str(i+1),ha='center',va='center',fontsize=9)
a.set(xlim=(-105,105),ylim=(-105,105),aspect='equal',title='Top view • numbered feeds');a.axis('off')
for x,w,h in [(0,96,2),(0,54,47.6),(66,2,47.6),(80,2,47.6),(94,2,47.6)]:
 b.add_patch(Rectangle((x,-49.6 if h==2 else -47.6),w,h,color='#607e8d'))
b.add_patch(Rectangle((0,0),40,3.2,color='#d1dfb7'));b.plot([0,25],[3.2,3.2],lw=3,color='#c4812a')
b.annotate('patch',xy=(14,4),xytext=(17,18),arrowprops={'arrowstyle':'->'});b.annotate('air groove',xy=(60,-30),xytext=(47,15),arrowprops={'arrowstyle':'->'})
b.set(xlim=(0,100),ylim=(-55,25),xlabel='Radius (mm)',ylabel='Height (mm)',title='Radial section • three grooves');fig.tight_layout();fig.savefig(FIG/'antenna-section.png',dpi=180);p.close()
fig,(a,b)=p.subplots(1,2,figsize=(9,3.1))
x=n.linspace(-180,180,721);lam=299792458/1575420000
for r in [.05,.1,.2]:
 a.plot(x,lam*1000/(2*n.pi)*n.angle(1+r*n.exp(1j*n.deg2rad(x))),label=f'r = {r}')
a.set(xlabel='Relative echo phase (degrees)',ylabel='Carrier range bias (mm)');a.legend(fontsize=8)
B=n.linspace(.25,2,200)
for s in [2,5,10]: b.plot(B,n.rad2deg(s*.001/B),label=f'{s} mm')
b.set(xlabel='Horizontal baseline (m)',ylabel='Heading standard deviation (degrees)');b.legend(fontsize=8)
for ax in [a,b]:ax.grid(alpha=.25)
fig.tight_layout();fig.savefig(FIG/'errors.png',dpi=180)
