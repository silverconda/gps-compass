"""Manufacturing geometry sketch and real-part field animation from calculated phasors."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
R=Path(__file__).resolve().parents[1];G=R/'figures';D=R/'data'
def main():
    f=plt.figure(figsize=(11.7,8.3));a=f.add_subplot(121,projection='3d');b=f.add_subplot(122)
    t=np.linspace(0,2*np.pi,120);ct=np.cos(t);st=np.sin(t)
    for inn,out,lo,hi in [(0,96,-49.57,-47.57),(0,54,-47.57,0),(66,68,-47.57,0),(80,82,-47.57,0),(94,96,-47.57,0),(0,40,0,3.2)]:
        color='#74909a' if hi<=0 else '#b5c895'
        for radius in [out,inn]:
            if radius:a.plot_surface(np.tile(radius*ct,(2,1)),np.tile(radius*st,(2,1)),np.tile([[lo],[hi]],(1,len(t))),color=color,linewidth=0)
        a.plot_surface(np.outer([inn,out],ct),np.outer([inn,out],st),np.full((2,len(t)),hi),color=color)
    verts=[(-24.94,-24.94,3.24),(24.94,-24.94,3.24),(24.94,24.94,3.24),(-24.94,24.94,3.24)]
    a.add_collection3d(Poly3DCollection([verts],facecolor='#ca903e',edgecolor='#815722'))
    a.view_init(32,-47);a.set(xlim=(-100,100),ylim=(-100,100),zlim=(-50,15),xlabel='x (mm)',ylabel='y (mm)',zlabel='z (mm)',title='Reference design, 3D geometry');a.set_box_aspect((2,2,.65))
    from matplotlib.patches import Circle,Rectangle
    for r in [54,66,68,80,82,94,96]:b.add_patch(Circle((0,0),r,fill=False,edgecolor='#546e7a'))
    b.add_patch(Circle((0,0),40,facecolor='#d1dfbd'));b.add_patch(Rectangle((-24.94,-24.94),49.88,49.88,color='#d49b43'))
    for i,(x,y) in enumerate([(12,0),(0,12),(-12,0),(0,-12)],1):b.plot(x,y,'k.');b.text(x*1.55-1.5,y*1.55-1.5,str(i))
    b.set(xlim=(-100,100),ylim=(-100,100),aspect='equal',xlabel='x (mm)',ylabel='y (mm)',title='Plan view and four feed locations')
    f.suptitle('Four-point-fed L1 patch and three concentric grooves',y=.93,fontsize=20)
    f.text(.1,.11,'Patch side 49.88 mm   •   Outer diameter 192 mm   •   Nominal groove depth 47.57 mm')
    f.text(.1,.07,'Dimensional illustration. The wave study uses a 2D cross-section and a line source; feed and heading studies use separate response models.',fontsize=9)
    f.savefig(G/'geometry-3d.png',dpi=145);plt.close(f)
    arrays=[np.load(D/f'field-{d}.npz') for d in (0,48)]
    fig,axes=plt.subplots(1,2,figsize=(9,3.7),layout='constrained');ims=[];fields=[]
    for ax,s,d in zip(axes,arrays,(0,48)):
        xx=abs(s['x'])<=155;zz=(s['z']>=-85)&(s['z']<=125)
        v=s['field'][zz][:,xx];g=s['ground'][zz][:,xx];fields.append((v,g))
    vmax=max(np.quantile(abs(v[~g]),.97) for v,g in fields)
    for ax,(v,g),d in zip(axes,fields,(0,48)):
        cm=plt.get_cmap('RdBu_r').copy();cm.set_bad('#77858b');ims.append(ax.imshow(np.ma.array(v.real,mask=g),extent=(-155,155,-85,125),origin='lower',cmap=cm,vmin=-vmax,vmax=vmax));ax.set(title='Flat' if d==0 else '48 mm grooves',xlabel='x (mm)',ylabel='z (mm)')
    title=fig.suptitle('2D calculated H field');frames=[]
    for deg in range(0,360,15):
        for im,(v,g) in zip(ims,fields):im.set_data(np.ma.array((v*np.exp(-1j*np.deg2rad(deg))).real,mask=g))
        title.set_text(f'2D calculated H field • phase {deg}° • shared signed color scale');fig.canvas.draw()
        frames.append(Image.fromarray(np.asarray(fig.canvas.buffer_rgba())[:,:,:3].copy()))
    frames[0].save(G/'wave-cycle.gif',save_all=True,append_images=frames[1:],duration=110,loop=0)
    plt.close(fig)
if __name__=='__main__':main()
