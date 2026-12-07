from pathlib import Path
import json,textwrap
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import FancyArrowPatch,Rectangle,Arc
from matplotlib.ticker import MaxNLocator
R=Path(__file__).resolve().parents[1];D=R/'data';G=R/'figures'
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':'#183849','axes.titlecolor':'#183849','axes.titlesize':12,'savefig.facecolor':'white','axes.prop_cycle':plt.cycler(color=['#096b85','#db762d','#318564','#8a579e','#be4554','#7a7721'])})
c=pd.read_csv(D/'heading-cases.csv');waves=pd.read_csv(D/'wave-runs.csv');feed=pd.read_csv(D/'feed-tolerances.csv.gz');patch=pd.read_csv(D/'patch-sizing.csv')
raw=np.load(D/'epoch-errors.npz');z=raw['error_deg'];ci=pd.read_csv(D/'paired-intervals.csv');sky=pd.read_csv(D/'sky-quality.csv.gz');scenes=list(c.scene.unique())
fixed=c.query('baseline_m==1 and pitch_deg==0 and mask_deg==10 and pco_mm==3')
pdf=PdfPages(R/'Results-Atlas.pdf');catalog=[]
def page(group,title,sub,layout=(1,1)):
    f,ax=plt.subplots(*layout,figsize=(11.7,8.3),squeeze=False)
    f.subplots_adjust(left=.10,right=.94,bottom=.23,top=.80,wspace=.33,hspace=.61)
    f.text(.065,.945,group.upper(),color='#096b85',fontsize=11,weight='bold')
    f.text(.065,.885,title,fontsize=22,color='#173848',weight='bold');f.text(.065,.842,sub,fontsize=10,color='#40565e')
    return f,ax.ravel()
def end(f,name,cap):
    i=len(catalog)+1;fn=f'{i:02d}-{name}.png'
    f.text(.065,.14,'READING THE RESULT',fontsize=9,weight='bold',color='#096b85')
    f.text(.065,.114,textwrap.fill(cap,143),fontsize=10,va='top',linespacing=1.32)
    f.text(.94,.033,f'L1 COMPASS   /   {i:02d}',ha='right',fontsize=8,color='#526871')
    catalog.append((fn,f.texts[1].get_text(),cap,f.texts[0].get_text()))
    pdf.savefig(f);f.savefig(G/fn,dpi=145);plt.close(f)
def heat(ax,df,row,col,val,title,unit,fmt='.2f',annotate=True):
    tab=df.pivot(index=row,columns=col,values=val)
    im=ax.imshow(tab,origin='lower',aspect='auto',cmap='viridis')
    ax.set(xticks=range(len(tab.columns)),xticklabels=[f'{v:g}' if isinstance(v,(float,int)) else v for v in tab.columns],yticks=range(len(tab)),yticklabels=[f'{v:g}' if isinstance(v,(float,int)) else v for v in tab.index],title=title)
    if annotate:
        for y,line in enumerate(tab.values):
            for x,v in enumerate(line):ax.text(x,y,format(v,fmt),ha='center',va='center',fontsize=8,color='black' if im.norm(v)>.65 else 'white')
    ax.figure.colorbar(im,ax=ax,shrink=.8,label=unit)
def label(ax,x,y):ax.set_xlabel(x);ax.set_ylabel(y);ax.grid(alpha=.2)
f,ax=page('Research map','Three experiments, three kinds of evidence','Separate the antenna geometry, electrical response and navigation estimator before interpreting an improvement.')
a=ax[0];a.set(xlim=(0,10),ylim=(0,4));a.axis('off')
for y,title,body,color in [(3.25,'2D wave equation','Flat land and three grooves • field maps, arc cuts, grid and boundary checks','#dceef1'),(2.05,'Feed and patch models','Manufacturing spread • resonant frequency, balance, PCO and residual PCV','#fce8d6'),(.85,'Ray and heading models','Two antennas • six reflector scenes • paired skies, signed bias and tail error','#dceee2')]:
    a.add_patch(Rectangle((.1,y-.42),9.7,.84,fc=color,ec='none'));a.text(.35,y,title,fontsize=14,weight='bold',va='center');a.text(3.20,y,body,va='center',fontsize=10)
end(f,'experiment-map','The three studies answer different questions. In the heading experiment 0, 6 and 12 dB of ground-echo rejection are imposed independently of the 2D wave model. Only calibrated three-dimensional fields or measurements could identify the actual rejection of a particular patch and choke.')
f,ax=page('Geometry diagram','How a phase error reaches the compass','Level platform shown; x is east and y is north in the baseline sketch.',(1,2))
a,b=ax
for x in [0,1]:a.plot(x,1,'o',ms=12,color='#096b85')
a.plot([0,1],[1,1],lw=2);a.axhline(0,color='#4e6257');a.annotate('direct ray',(1,1),(-.45,2.05),arrowprops={'arrowstyle':'->'});a.plot([-.55,.05,1],[.65,0,1],color='#db762d');a.text(-.1,.18,'ground echo');a.text(-.1,1.12,'rear');a.text(.92,1.12,'front');a.set(xlim=(-.6,1.45),ylim=(-.2,2.25),title='Direct signal and a coherent echo');a.axis('off')
b.plot([0,0],[0,1],lw=3,label='mechanical baseline');b.plot([0,.20],[0,1],lw=3,label='electrical baseline');b.plot([0,.2],[1,1],'k:');b.annotate('differential offset',(.12,1),(.3,.8),arrowprops={'arrowstyle':'->'});b.set(xlim=(-.4,.95),ylim=(-.15,1.2),title='Sideways electrical displacement');b.set_xlabel('East (schematic)');b.set_ylabel('North (schematic)');b.legend(loc='lower right',fontsize=8)
end(f,'geometry','A common translation of both antennas cancels in a short-baseline phase difference. If the front phase center alone moves 3 mm right on a north-facing 1 m baseline, the apparent heading moves by arctan(0.003) = 0.1719°. Echo phase can introduce a direction-dependent error on top of this displacement.')
for comp in ['ground rejection','phase calibration']:
 f,ax=page('Paired inference',('Where ground-echo rejection helps' if comp=='ground rejection' else 'Where phase calibration helps'),'1 m level baseline • 10° mask • 3 mm differential offset • 2,000 paired bootstrap resamples',(1,2))
 sub=ci[ci.comparison==comp].set_index('scene').loc[scenes];y=np.arange(6);a,b=ax
 a.barh(y-.17,sub.before,height=.33,label='before');a.barh(y+.17,sub.after,height=.33,label='after');a.set(yticks=y,yticklabels=scenes,xlabel='RMS heading error (deg)');a.invert_yaxis();a.legend()
 b.errorbar(sub.improvement_deg,y,xerr=[sub.improvement_deg-sub.lo95,sub.hi95-sub.improvement_deg],fmt='o',capsize=4);b.axvline(0,color='gray',ls=':');b.set(yticks=y,yticklabels=[],xlabel='RMS reduction (deg); 95% interval');b.invert_yaxis();b.grid(alpha=.2)
 end(f,comp.replace(' ','-'),'Ground rejection changes the assumed voltage of the ground ray only. Phase calibration removes the known differential PCO and PCV with the ground rejection held at 12 dB. Intervals quantify finite synthetic sky sampling; uncertainty about the scene model, waveform tracking and prototype is outside these intervals.')
for sc in scenes:
 f,ax=page('Environment study',sc,'One sky bank reused across all parameter changes; statistics conditional on accepted geometry.',(2,2))
 a,b,g,h=ax;sub=c.query('scene==@sc and pco_mm==3 and mask_deg==10 and pitch_deg==0 and calibrated==0')
 for att,group in sub.groupby('ground_atten_db'):
    a.plot(group.baseline_m,group.rms_deg,'o-',label=f'{att} dB');row=group.query('baseline_m==1').iloc[0];ev=z[int(row['case'])];ev=np.sort(abs(ev[np.isfinite(ev)]))
    b.plot(ev,np.arange(1,len(ev)+1)/len(ev),label=f'{att} dB')
 a.legend(fontsize=8);label(a,'Baseline (m)','RMS (deg)');a.set_title('Baseline and ground rejection');label(b,'Absolute heading error (deg)','Cumulative fraction');b.set_title('Tail behavior at 1 m')
 sg=c.query('scene==@sc and pco_mm==3 and mask_deg==10 and ground_atten_db==12 and calibrated==0')
 heat(g,sg,'pitch_deg','baseline_m','p95_abs_deg','95th percentile at 12 dB','deg');g.set(xlabel='Baseline (m)',ylabel='Pitch (deg)')
 ss=sky[sky.scene==sc].groupby('mask_deg').accepted.mean();h.bar(ss.index.astype(str),ss,color='#318564');h.set(ylim=(0,1.12),xlabel='Elevation mask (deg)',ylabel='Usable fraction',title='Geometry after screening')
 t=ci[(ci.scene==sc)&(ci.comparison=='ground rejection')].iloc[0];end(f,sc.lower().replace(' ','-'),f'At 1 m, the paired RMS changes from {t.before:.3f}° to {t.after:.3f}° when the imposed ground-ray attenuation increases from 0 to 12 dB. {int(t.N)} of 384 skies pass the reference cut. The upper right includes every accepted error, even when a tail lies well beyond the RMS.')
f,ax=page('Sky and observability','What the elevation mask costs','Availability here means at least five visible satellites and centered geometry condition number below 50.',(1,2))
for sc in scenes:
 ss=sky[sky.scene==sc].groupby('mask_deg');ax[0].plot([10,20,30],ss.accepted.mean(),'o-',label=sc);ax[1].plot([10,20,30],ss.n_visible.mean(),'o-',label=sc)
for a in ax:a.set_xticks([10,20,30]);a.grid(alpha=.2);a.set_xlabel('Mask (deg)')
ax[0].set_ylabel('Accepted fraction');ax[1].set_ylabel('Mean visible satellites');ax[1].legend(fontsize=8)
end(f,'availability','Counts refer to independent synthetic skies, not receiver time to fix. Every attenuation and calibration treatment within a given scene and mask uses the same accepted epochs. A mask change also changes the population of retained skies.')
f,ax=page('Paired geometry','A shared sky before and after obstruction','One realized candidate sky, illustrated for the open field and street canyon.',(1,2))
for a,sc in zip(ax,['Open field','Street canyon']):
 e=raw['el_deg'][0];az=raw['az_deg'][0];diff=(az-90+180)%360-180;ok=e>=10
 if sc=='Street canyon':ok&=~(((abs(diff)<62)|(abs(diff)>118))&(e<66))
 rr=(90-e)/90;a.scatter(rr*np.sin(np.deg2rad(az)),rr*np.cos(np.deg2rad(az)),c=np.where(ok,'#127486','#c9ccd0'),s=55)
 for r in [1,2/3,1/3]:a.add_patch(plt.Circle((0,0),r,fill=False,alpha=.2))
 a.text(0,1.02,'N',ha='center');a.set(xlim=(-1.15,1.15),ylim=(-1.15,1.15),aspect='equal',title=f'{sc} • {sum(ok)} visible');a.axis('off')
end(f,'sky-diagram','Zenith is at the center. Angular radius is proportional to zenith angle. Gray points are removed by a mask or by the assumed buildings. The same underlying sky can yield very different baseline geometry at two sites.')
f,ax=page('Design limits','How baseline length changes the PCO penalty','Analytical transverse-only offset; independent of multipath or satellite geometry.',(1,2))
B=np.linspace(.2,2.5,200);off=np.linspace(0,5,151);Z=np.rad2deg(np.arctan2(off[:,None]/1000,B))
im=ax[0].pcolormesh(B,off,Z,cmap='magma',shading='auto');ax[0].set(xlabel='Horizontal baseline (m)',ylabel='Differential offset (mm)');f.colorbar(im,ax=ax[0],label='Heading error (deg)')
for target in [.05,.1,.25]:ax[1].plot(B,1000*B*np.tan(np.deg2rad(target)),label=f'{target}°')
label(ax[1],'Horizontal baseline (m)','Allowable offset (mm)');ax[1].legend()
end(f,'budget','The 0.1° limit on a 1 m horizontal baseline permits 1.745 mm transverse offset if that single term consumes the entire budget. With receiver noise, multipath and reference uncertainty, the antenna allocation must be smaller.')
f,ax=page('Analytical patch model','Patch dimensions and dielectric tolerance','Half-wave cavity estimate with effective permittivity and fringing-edge correction.',(1,2))
for er in [3.2,3.55,3.9]:
 g=patch[np.isclose(patch.er,er)&np.isclose(patch.h_mm,3.2)];ax[0].plot(g.side_mm,g.resonance_MHz,label=f'εr = {er}')
ax[0].axhline(1575.42,ls=':',color='k');label(ax[0],'Patch side (mm)','Modal frequency (MHz)');ax[0].legend()
g=patch[np.isclose(patch.side_mm,49.9)]
heat(ax[1],g,'h_mm','er','resonance_MHz','Side fixed at 49.9 mm','MHz',annotate=False);ax[1].set(xlabel='Relative permittivity',ylabel='Substrate height (mm)');ax[1].set_xticks([0,3,6,9,12,14],['3.20','3.35','3.50','3.65','3.80','3.90'])
end(f,'patch-sizing','The model sweeps 61 side lengths, seven heights and 15 permittivities. It locates a first geometry for a solver. Probe inductance, finite ground and the feed network can move the match minimum away from this modal estimate.')
f,ax=page('Feed tolerance ensemble','Which feed errors affect broadside polarization?','256 synthetic units per cell • independent Gaussian port phase and log-amplitude errors.',(1,2))
for a,ports in zip(ax,[2,4]):
 g=feed.query('ports==@ports and arm_pco_sd_mm==0').groupby(['phase_sd_deg','amp_sd_db']).feed_ar_db.quantile(.95).reset_index()
 heat(a,g,'phase_sd_deg','amp_sd_db','feed_ar_db',f'{ports} feed points • 95th percentile','dB');a.set(xlabel='Per-port amplitude SD (dB)',ylabel='Per-port phase SD (deg)')
end(f,'axial-ratio','Each opposing pair in the four-feed surrogate samples the same desired mode. Averaging independent port errors can improve balance; correlated hybrid and routing errors need separate characterization. This is a two-mode broadside feed-balance model.')
for value,unit,title in [('pcv_rms_mm','mm','Residual phase-center variation'),('east_mm','mm','East phase-center offset distribution')]:
 f,ax=page('Feed tolerance ensemble',title,'Amplitude SD 0.75 dB • phase SD 5° • each box contains 256 synthetic units.',(1,2))
 for a,ports in zip(ax,[2,4]):
    sel=feed.query('ports==@ports and amp_sd_db==0.75 and phase_sd_deg==5')
    a.boxplot([g[value] for _,g in sel.groupby('arm_pco_sd_mm')],tick_labels=['0','2','6'],showfliers=True,flierprops=dict(markersize=2))
    label(a,'Effective per-arm displacement SD (mm)',f'{value} ({unit})');a.set_title(f'{ports} ports')
 end(f,value,'Effective arm displacements change response phase with direction. Every unit is fitted over the same weighted sky. The spread of its fitted center and its residual after that fit describe different errors. All four arms here are mathematical modal contributions, not independently measured patch phase centers.')
f,ax=page('Feed phase maps','How an individual unit varies across the sky','Same random unit and error draws; full circle of azimuth and eight elevation rings.',(1,2))
m=pd.read_csv(D/'feed-maps.csv')
for a,ports in zip(ax,[2,4]):
 g=m[m.ports==ports].pivot(index='el_deg',columns='az_deg',values='pcv_mm')
 limit=max(abs(m.pcv_mm));im=a.imshow(g,aspect='auto',origin='lower',extent=(-7.5,352.5,5,85),vmin=-limit,vmax=limit,cmap='RdBu_r')
 a.set(xlabel='Azimuth (deg)',ylabel='Elevation (deg)',title=f'{ports} ports • residual PCV');f.colorbar(im,ax=a,label='mm')
end(f,'pcv-maps','Common color scales allow direct comparison. Removing a fitted displacement eliminates a first-order translation signature. Angular residuals can remain because imperfectly balanced modal components interfere differently as the arrival direction changes.')
for val,lab in [('amplitude','Magnitude of the calculated H field'),('phase','Phase of the calculated H field')]:
 f,ax=page('2D wave-equation solution',lab,'L1 • 2 mm grid • 168 mm absorbing layer • identical line-source distribution and total drive.',(1,2))
 arrays=[np.load(D/f'field-{d}.npz') for d in [0,48]]
 norm=max(abs(s['field']).max() for s in arrays)
 for a,s,d in zip(ax,arrays,[0,48]):
    F=s['field'];v=20*np.log10(np.maximum(abs(F)/norm,1e-6)) if val=='amplitude' else np.rad2deg(np.angle(F))
    v=np.ma.array(v,mask=s['ground']|((abs(F)/norm<.005) if val=='phase' else False));cmap=plt.get_cmap('magma' if val=='amplitude' else 'twilight').copy();cmap.set_bad('#bdc4c5')
    im=a.imshow(v,origin='lower',extent=(s['x'][0]-1,s['x'][-1]+1,s['z'][0]-1,s['z'][-1]+1),vmin=-50 if val=='amplitude' else -180,vmax=0 if val=='amplitude' else 180,cmap=cmap)
    a.set(xlim=(-160,160),ylim=(-105,130),title='Flat conductor' if d==0 else '48 mm grooves',xlabel='x (mm)',ylabel='z (mm)');f.colorbar(im,ax=a,shrink=.73,label='dB rel. shared peak' if val=='amplitude' else 'deg')
 end(f,'wave-'+val,'Gray denotes conductor or masked weak phase. Horizontal magnetic polarization in this invariant cross-section permits a groove mode. The source is fixed above the central land. A 2D magnetic field cannot provide the 3D patch axial ratio, realized gain, S parameters or GNSS phase-center calibration.')
f,ax=page('2D finite-radius sampling','Where the grooves change the angular field','At 175 mm radius • 0° upward • ±180° downward • amplitudes referenced to one flat-case upper peak.')
a=ax[0];ar=pd.read_csv(D/'wave-arcs.csv.gz');sel=ar.query('GHz==1.57542 and grid_mm==3 and absorber_mm==336')
norm=np.max(np.hypot(sel[sel.depth_mm==0].H_re,sel[sel.depth_mm==0].H_im))
for d in [0,24,42,48]:
 g=sel[sel.depth_mm==d];a.plot(g.angle_deg,20*np.log10(np.maximum(np.hypot(g.H_re,g.H_im)/norm,1e-9)),label=f'{d} mm')
label(a,'Angle from upward normal (deg)','Arc amplitude (dB)');a.legend(ncol=4);a.set_xlim(-180,180)
end(f,'angular-fields','The curves sample one circular path through air. These are finite-radius amplitude patterns. The magnitude is on a shared scale; the absolute ordinate is not antenna gain. Depth can improve rejection in one sector while increasing field elsewhere.')
f,ax=page('2D geometry sweep','Groove depth changes the field nonmonotonically','3 mm spatial grid • 336 mm absorbing layer • all grooves changed together.',(1,2))
g=waves.query('grid_mm==3 and absorber_mm==336')
heat(ax[0],g,'depth_mm','GHz','upper_lower_arc_db','Upper/lower sector contrast','dB',fmt='.1f');ax[0].set(xlabel='Frequency (GHz)',ylabel='Groove depth (mm)');ax[0].tick_params(axis='x',rotation=50)
for f0 in [1.45,1.57542,1.70]:
 gg=g[np.isclose(g.GHz,f0)];ax[1].plot(gg.depth_mm,gg.upper_lower_arc_db,'o-',label=f'{f0:.3f} GHz')
label(ax[1],'Depth (mm)','Upper/lower sector contrast (dB)');ax[1].legend()
end(f,'groove-sweep','Metric = 10 log10 of the upper-sector mean |H|² divided by the lower-sector mean, each ±45° about its normal. Groove boundaries are staircase approximations. An effective choke depth for this 2D source is not automatically an optimum for a quad-fed 3D patch.')
f,ax=page('Numerical verification','Mesh and open-boundary sensitivity','At L1 • the algebraic solver residual and the physical-domain error are different checks.',(1,2))
for d in [0,48]:
 g=waves.query('GHz==1.57542 and depth_mm==@d and absorber_mm==168');ax[0].plot(g.grid_mm,g.upper_lower_arc_db,'o-',label=f'{d} mm depth')
 g=waves.query('GHz==1.57542 and depth_mm==@d and grid_mm==3');ax[1].plot(g.absorber_mm,g.upper_lower_arc_db,'o-',label=f'{d} mm depth')
label(ax[0],'Grid spacing (mm)','Sector contrast (dB)');label(ax[1],'Absorber thickness (mm)','Sector contrast (dB)');ax[0].legend();ax[1].legend()
end(f,'convergence','Thin absorbers noticeably shift results; the default 120 mm screening run should not be used for precise comparisons. The 432 to 576 mm check tests the two endpoint depths at L1. Other frequencies and depths have a 120 versus 336 mm comparison. Absolute calibration would require further checks and a 3D model.')
f,ax=page('Published hardware benchmark','What measurements from another antenna show','Tripathi, Elmarissi & Caizzone (2025), Table 1 • L1 dielectric resonator antenna and vertical choke rings.')
a=ax[0];x=np.arange(4);a.bar(x-.18,[3.7,2.9,6.2,11.5],.36,label='without rings');a.bar(x+.18,[5.4,1.8,7.3,22],.36,label='with rings');a.set_xticks(x,['Zenith realized gain','Zenith axial ratio','Horizon axial ratio','Front/back ratio']);a.set_ylabel('Reported dB');a.legend()
end(f,'published-benchmark','For this published design, front/back ratio improved from 11.5 to 22 dB while horizon axial ratio increased from 6.2 to 7.3 dB. Lower axial ratio is preferable. These observations motivate testing multiple metrics; the numerical values belong to that paper and are not validation of the present patch.')
orb=pd.read_csv(D/'orbital-tracks.csv.gz');tracks=pd.read_csv(D/'orbital-sky.csv.gz')
for site in ['Bogota','Midlatitude','High latitude']:
 f,ax=page('Nominal constellation',site+' • one simulated day','24 synthetic circular-orbit satellites • 55° inclination • 2-minute sampling • 1 m north-facing static compass.',(2,2))
 a,b,g,h=ax;ts=tracks[tracks.site==site]
 for prn,grp in ts.groupby('satellite_idx'):
    a.scatter(grp.elapsed_s/3600,grp.el_deg,s=1,alpha=.6)
 a.set(title='Visible satellite arcs',xlabel='Elapsed time (h)',ylabel='Elevation (deg)')
 gg=orb[(orb.site==site)&(orb.scene=='facade')&(orb.ground_atten_db==0)]
 for mask,grp in gg.groupby('mask_deg'):b.plot(grp.elapsed_s/3600,grp.visible,label=f'{mask}° mask',lw=1)
 b.set(title='Obstructed sky',xlabel='Elapsed time (h)',ylabel='Visible count');b.legend(fontsize=7,ncol=3)
 for att,grp in orb[(orb.site==site)&(orb.scene=='facade')&(orb.mask_deg==10)].groupby('ground_atten_db'):
    g.plot(grp.elapsed_s/3600,grp.heading_error_deg,lw=.65,label=f'{att} dB')
 g.set(title='Accepted headings at 10° mask',xlabel='Elapsed time (h)',ylabel='Signed error (deg)');g.legend(fontsize=7)
 for scene,grp in orb[(orb.site==site)&(orb.ground_atten_db==0)].groupby('scene'):
    frac=grp.groupby('mask_deg').accepted.mean();h.plot(frac.index,frac,'o-',label=scene)
 h.set(title='Availability across the day',xlabel='Elevation mask (deg)',ylabel='Usable fraction',ylim=(-.02,1.03));h.legend(fontsize=7)
 end(f,site.lower().replace(' ','-')+'-tracks','Orbital motion and Earth rotation generate continuous sky tracks. Gaps in heading curves indicate failed geometry screening. Site names set latitude and longitude only; these are idealized satellites and environments rather than a reconstruction of a measured day.')
sr=pd.read_csv(D/'surface-response.csv.gz');sr=sr[np.isclose(sr.GHz,1.57542)]
f,ax=page('Material sensitivity','Reflection depends on angle and polarization','Homogeneous lossy half-spaces • assigned permittivity and conductivity • smooth surface at L1.',(1,2))
for mat,g in sr[sr.rms_roughness_m==0].groupby('material'):
 for a,col in zip(ax,['rs','rp']):a.plot(g.el_deg,np.hypot(g[col+'_re'],g[col+'_im']),label=mat)
for a,t in zip(ax,['TE polarization','TM polarization']):label(a,'Elevation above surface (deg)','Reflection coefficient magnitude');a.set_title(t)
ax[1].legend(fontsize=8)
end(f,'fresnel','The two linear components reflect differently. A circular incident wave therefore need not return as a pure wave of the opposite circular sense. Material properties are fixed example inputs, not measured soil, water or concrete samples.')
f,ax=page('Material sensitivity','How surface roughness affects the coherent echo','L1 • Gaussian surface-height approximation; diffuse scatter excluded.',(1,2))
for rough,g in sr[sr.material=='Seawater proxy'].groupby('rms_roughness_m'):
 ax[0].plot(g.el_deg,g.coherent_voltage_factor,label=f'{1000*rough:.0f} mm')
 ax[1].plot(g.el_deg,g.circular_incident_total_reflected_power,label=f'{1000*rough:.0f} mm')
label(ax[0],'Elevation (deg)','Coherent voltage factor');label(ax[1],'Elevation (deg)','Reflected/direct incident power ratio');ax[0].legend();ax[1].legend()
end(f,'roughness','At grazing incidence a given vertical surface displacement causes a smaller path-length change. Increasing roughness removes energy from the coherent reflected beam in this model; total multipath can still contain diffuse components. This is a propagation sensitivity study independent of the six navigation scenes.')
f,ax=page('Material sensitivity','From a smooth surface to a single-carrier bias','One illustrative TE receive channel • RMS over elevations 5–85° • 1.2 m above the interface.',(1,2))
srf=pd.read_csv(D/'single-ray-material-cases.csv').query('GHz==1.57542 and height_m==1.2')
f.subplots_adjust(left=.155,right=.94,wspace=.34)
for a,att in zip(ax,[0,12]):
 pvt=srf[srf.rejection_db==att].pivot(index='material',columns='rms_roughness_m',values='TE_rms_mm')
 im=a.imshow(pvt,aspect='auto',vmin=0,vmax=srf.TE_rms_mm.max(),cmap='viridis')
 a.set(xticks=range(4),xticklabels=['0','5','20','50'],yticks=range(len(pvt)),yticklabels=pvt.index if att==0 else [],xlabel='RMS roughness (mm)',title=f'{att} dB assumed rejection')
 for i,row in enumerate(pvt.values):
  for j,v in enumerate(row):a.text(j,i,f'{v:.2f}',ha='center',va='center',color='white' if im.norm(v)<.62 else 'black',fontsize=9)
 f.colorbar(im,ax=a,label='mm',shrink=.7)
end(f,'material-range','The received echo uses 0.35 cos(elevation) times the complex TE reflection and roughness factor. The receiver tracks the phase of the complex sum. Range error here is for one satellite and one antenna; the paired navigation experiment uses a separate scene model.')
pdf.close();(R/'data'/'plates.json').write_text(json.dumps(catalog,indent=2))
