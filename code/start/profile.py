"""Plot the early centreline data independently from the archived numerical profiles."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
d=Path('results')
x,a,b,ah,bh=np.loadtxt(d/'early.csv',delimiter=',',skiprows=1).T
fig=plt.figure(figsize=(10,5.5),dpi=160)
ink,teal,blue='#17354c','#007573','#2354a1'
fig.text(.119,.92,'How the flow recovers behind the cylinder',color=ink,weight=700,fontsize=18)
fig.text(.119,.863,'Re = 40    /    2.7 diameters of travel    /    Simulated centreline velocity',color='#476176',fontsize=12)
ax=fig.add_axes([.12,.452,.834,.315])
sub=fig.add_axes([.12,.138,.834,.214])
for plot in [ax,sub]:
    plot.spines[['top','bottom','left','right']].set_visible(False)
    plot.tick_params(labelsize=11,length=0,pad=6,colors='#364e67')
    plot.set(xlim=(.5,5.04),xticks=[.5,1,2,3,4,5])
    plot.grid(axis='y',color='#dbe6eb',lw=1)
    plot.axhline(0,color='#879eae',lw=.95)
    plot.axvline(2.55,color='#6b7c91',lw=1.3,ls='--')
ax.set_ylim(-.28,1.06)
ax.set_yticks([-.2,0,.25,.5,.75,1])
ax.plot(x,a,color=teal,lw=3,label='Astra')
ax.plot(x,b,color=blue,lw=1.5,ls=(0,(5,4)),label='Control')
ax.tick_params(labelbottom=False)
ax.set_ylabel('u / U',fontsize=13,labelpad=7,color=ink)
ax.legend(loc='upper left',frameon=False,ncols=2,fontsize=11.5,labelcolor=ink)
i=np.argmin(abs(x-2.55))
ax.plot(x[i],a[i],'o',ms=8,mec='white',mfc=teal)
ax.text(2.66,.20,'x / D = 2.55',fontsize=11,color=ink)
sub.plot(x,(a-b)*100,lw=2.3,color=blue)
sub.fill_between(x,0,(a-b)*100,color='#b8d5e9',alpha=.48)
sub.set_ylabel('Δu / U (%)',fontsize=12,labelpad=7,color=ink)
sub.set_xlabel('Distance from cylinder centre,  x / D',color=ink,fontsize=12,labelpad=8)
sub.set_title('Astra minus control',loc='left',fontsize=11.5,color=ink)
fig.savefig(d/'profile.png')
