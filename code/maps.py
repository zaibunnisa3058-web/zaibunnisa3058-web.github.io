"""Supplemental plots for the portfolio. Run from code with Python 3."""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from pathlib import Path
from cooling_network import energy_study
from structural import rail
from scipy.special import erfc
out=Path('maps')
out.mkdir(exist_ok=True)
pal=LinearSegmentedColormap.from_list('thermal',['#132d70','#0076ad','#10bcbf','#abe5c1','#ffe077','#fa7c35','#bd1d39'])
div=LinearSegmentedColormap.from_list('stress',['#112b7d','#167bae','#a4e4ea','#f1f6e9','#ffd183','#ef6532','#ac1834'])
teal='#037576'
ink='#112f45'
clay='#b94318'
plt.rcParams.update({'font.size':12,'axes.labelcolor':ink,'axes.spines.top':False,'axes.spines.right':False,
                     'axes.spines.left':False,'axes.spines.bottom':False,'axes.grid':False})
def plot(h=4.4):
    return plt.subplots(figsize=(9.6,h),layout='constrained')
def save(fig,name):
    fig.savefig(out/(name+'.png'),dpi=150)
    plt.close(fig)
fig,a=plot()
q=np.linspace(.3,1.2,121)
load=np.linspace(60,180,61)
rise=load[:,None]*np.array([energy_study(x)[1] for x in q])/120
r=a.contourf(q,load,rise,levels=np.linspace(.5,9,35),cmap=pal)
a.clabel(a.contour(q,load,rise,levels=[1,2,3,4,5,6,7,8],colors=ink,linewidths=.65),fmt='%g')
a.axhline(120,ls='--',c=ink,lw=1.15)
a.scatter([.60],[120],s=110,ec=ink,fc='white',zorder=5)
a.set(xlabel='Total water flow (L/min)',ylabel='Heat into water (W)')
fig.colorbar(r,ax=a,label='Bulk temperature rise (K)',ticks=range(1,10))
save(fig,'energy')
x,d,ref=rail(64)
X,Z=np.meshgrid(x,np.linspace(-.04,.04,17))
sigma=-500*np.minimum(np.minimum(X,1.2-X),.3)*Z/((.04*.08**3-.032*.072**3)/12)/1e6
fig,a=plot(3.4)
c=a.pcolormesh(X,Z*1e3,sigma,shading='gouraud',cmap=div,vmin=-8.5,vmax=8.5)
a.set(xticks=np.linspace(0,1.2,5),yticks=[-40,-20,0,20,40],xlabel='Distance from left support (m)',ylabel='Height from centre (mm)')
fig.colorbar(c,ax=a,label='Axial stress (MPa)')
save(fig,'rail')
fig,a=plot()
g=np.logspace(-1,1,151)
for n,col in [(.6,teal),(1,ink),(1.4,clay)]:
    a.plot(g,g**(n-1),lw=2.5,label=f'n = {n:g}',c=col)
a.set(xscale='log',xlabel='Shear rate / reference shear rate',ylabel='Viscosity / reference viscosity',xticks=[.1,.2,.5,1,2,5,10],xticklabels=['0.1','0.2','0.5','1','2','5','10'])
a.grid(alpha=.22);a.legend(frameon=False)
save(fig,'fsi')
fig,a=plot()
k=np.linspace(.3,3,211)
a.plot(k,1/k,lw=2.8,c=teal)
a.plot([.5,1,2],[2,1,.5],'o',ms=9,c=clay)
a.set(xlabel='Permeability / reference permeability',ylabel='Pressure drop / reference drop',xlim=(.25,3.1),ylim=(0,3.5))
a.grid(alpha=.22)
save(fig,'reactor')
fig,a=plot()
# Classical constant flux limit for a semi infinite medium.
eta=np.linspace(0,3,401)
theta=np.exp(-eta**2)-np.sqrt(np.pi)*eta*erfc(eta)
assert np.min(theta)>0 and np.all(np.diff(theta)<0) and theta[0]==1
a.plot(eta,theta,c=clay,lw=2.6);a.fill_between(eta,0,theta,color='#fa772e',alpha=.14)
a.set(xlim=(0,3),ylim=(0,1.05),xlabel='Similarity coordinate   η',ylabel='Temperature rise / wall rise')
a.grid(alpha=.22);save(fig,'nanofluid')
# Series solution compared to the grid integral for fully developed flow.
section=np.loadtxt(Path(__file__).with_name('section.csv'),skiprows=1,delimiter=',')
fig,a=plot()
for h,col in [(1.,teal),(.9,clay)]:
    subset=section[np.isclose(section[:,0],h)]
    dx=2000/subset[:,1]
    err=subset[:,6]
    a.loglog(dx,err,'o-',lw=2.5,c=col,ms=8,label=f'Height {h:.2f} mm')
    p=np.log(err[:-1]/err[1:])/np.log(2)
    assert np.all(abs(p-2)<.01)
a.set(xticks=[5,10,20],xticklabels=['5','10','20'],xlabel='Grid spacing (µm)',ylabel='Relative flow difference (%)',
      yticks=[.005,.01,.02,.04,.08],yticklabels=['0.005','0.010','0.020','0.040','0.080'],xlim=(4,25),ylim=(.003,.12))
a.minorticks_off()
a.grid(alpha=.24)
a.legend(loc='upper left',frameon=False)
save(fig,'refinement')
