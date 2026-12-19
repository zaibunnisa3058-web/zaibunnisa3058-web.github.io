"""Run in the TI01 folder after thermal.py."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np
from thermal import solve
plt.rcParams.update({'font.size':11,'axes.spines.right':False,'axes.spines.top':False,'axes.titleweight':'bold','axes.labelcolor':'#243e55','text.color':'#142f47','axes.edgecolor':'#869ca7','legend.frameon':False,'figure.dpi':160})
blue,red,green='#1e599c','#b74322','#007372'
x,y,l,c,_=solve(4)
fig,ax=plt.subplots(1,2,figsize=(11.4,4.6),layout='constrained')
for p,F,name in zip(ax,[l,c],['Lid facing the pad','Lid facing the coolant']):
    m=p.imshow(F,extent=(0,100,0,64),origin='lower',cmap='inferno',vmin=30,vmax=40,interpolation='nearest')
    p.add_patch(Rectangle((32,14),36,36,lw=1.3,ls='--',ec='white',fill=False))
    p.set(title=name,xlabel='x (mm)',ylabel='y (mm)',yticks=[0,16,32,48,64])
    p.text(50,32,f'{F.max():.2f} °C',ha='center',va='center',weight='bold',color='#152d43',bbox=dict(boxstyle='round,pad=.22',fc='white',ec='none',alpha=.9))
fig.colorbar(m,ax=ax,shrink=.8,label='Temperature (°C)')
plt.savefig('maps.png',bbox_inches='tight');plt.close()
g,l,u,b,w,_=np.loadtxt('sweep.csv',delimiter=',',skiprows=1).T
fig,(a,c)=plt.subplots(1,2,figsize=(11.4,4.8),layout='constrained')
for p in a,c:
    p.set_xlim(.68,.92);p.set_xticks([.68,.74,.8,.86,.92]);p.set_xlabel('Assembled gap (mm)')
    p.grid(axis='y',alpha=.25);p.axvspan(.74,.86,color='#c3e6de',alpha=.5)
a.fill_between(g,l,u,color=blue,alpha=.16);a.plot(g,l,color=blue,lw=2);a.plot(g,u,color=blue,lw=2)
for v in (10,30):a.axhline(v,color=red,ls='--')
a.set(ylabel='Compression (%)',title='Range across free pad thicknesses',ylim=(0,40))
a.text(.8,36,'B gap range',ha='center',color=green,weight='bold')
for v,t in [(1.04,34),(.96,5)]:a.text(.69,t,str(v)+' mm free',color=blue)
c.plot(g,b,color=green,lw=2.5,label='Base contact resistance')
c.plot(g,w,color=blue,lw=2.5,label='Higher contact resistance')
c.axhline(55,color=red,ls='--',label='55 °C screening limit')
c.set(ylim=(46,56),ylabel='Heater surface (°C)',title='Peak estimate at 60 W')
c.legend(fontsize=10,loc='lower right')
plt.savefig('gap.png',bbox_inches='tight');plt.close()
