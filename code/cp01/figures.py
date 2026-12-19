"""Produce figures, station records and Tecplot fields after solve.py and reduce.py."""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import zipfile
plt.rcParams.update({'font.size':11,'axes.spines.right':False,'axes.spines.top':False,'axes.titleweight':'bold','axes.labelcolor':'#243e55','text.color':'#142f47','axes.edgecolor':'#869ca7','legend.frameon':False,'figure.dpi':150})
blue,red,green='#1e599c','#be4526','#007372'
def save(name):
    plt.savefig(name+'.png',bbox_inches='tight',pad_inches=.16)
    plt.close()
u,p=[np.load('fields/'+name+'.npz') for name in ['uniform','pad']]
x,y,z=(p[k] for k in ['x','y','z'])
# Two views have independent drawing scales.
fig,(a,b)=plt.subplots(1,2,figsize=(10,4),width_ratios=[1,1.65],layout='constrained')
a.add_patch(Rectangle((0,0),14,12,fc='#dce5e9',ec='#223f54'))
a.add_patch(Rectangle((5,6),4,3,fc='#79d5db',ec='#186478'))
a.plot([0,14],[0,0],c=red,lw=4)
a.text(7,7.5,'4 × 3',ha='center',va='center',weight='bold')
a.text(7,3,'6 mm base',ha='center')
a.text(7,10.4,'3 mm cover',ha='center',va='center')
a.set(aspect='equal',xticks=[0,5,9,14],yticks=[0,6,9,12],xlim=(-.1,14.1),ylim=(-.15,12.1),xlabel='Width y (mm)',ylabel='Height z (mm)',title='One channel pitch')
b.set(aspect='equal',xlim=(0,180),ylim=(0,84),xticks=[0,36,72,108,144,180],yticks=np.arange(0,85,14),title='Six repeated pitches',xlabel='Distance from inlet x (mm)',ylabel='Active width (mm)')
for i in range(6):
    b.add_patch(Rectangle((0,14*i),180,14,fc='#e6edf0',ec='#a4b5bd'))
    b.add_patch(Rectangle((0,14*i+5),180,4,fc='#79d5db',ec='#186478',lw=.8))
    b.annotate('',xy=(44,14*i+7),xytext=(8,14*i+7),arrowprops=dict(arrowstyle='->',color='#143f6c'))
b.add_patch(Rectangle((72,0),36,84,fc='#f9ad7b',alpha=.6))
b.vlines([72,108],0,84,color=red)
b.text(90,42,'36 mm strip',rotation=90,va='center',ha='center',c='#812718',weight='bold')
save('geometry')
fig,ax=plt.subplots(1,2,figsize=(11,3.8),layout='constrained')
for a,case,label in zip(ax,[u,p],['Full length','36 mm strip']):
    I=a.imshow(np.tile(case['base'],(1,6)).T,extent=(0,180,0,84),origin='lower',cmap='inferno',vmin=27,vmax=41,interpolation='nearest')
    a.set(title=label+'   /   '+f"{case['base'].max():.2f} °C peak",xticks=np.arange(0,181,36),yticks=np.arange(0,85,21),xlabel='Distance from inlet (mm)')
ax[0].set_ylabel('Active width (mm)')
fig.colorbar(I,ax=ax,shrink=.77,label='Base temperature (°C)')
save('map')
fig,ax=plt.subplots(1,2,figsize=(11,4.1),layout='constrained')
S=np.genfromtxt('summary.csv',delimiter=',',names=True,dtype=None,encoding='utf8')
a,b=ax
a.axvspan(72,108,color='#fae9e2')
for case,c,shape,tag in zip([u,p],[green,red],['uniform','pad'],['Full length','36 mm strip']):
    a.plot(x,case['base'].max(axis=1),color=c,lw=2.4,label=tag)
    a.plot(np.r_[0,x+.25],np.r_[25,case['bulk']],ls='--',color=c,lw=1.8)
    r=S[(S['shape']==shape)&(S['nx']==360)&(S['nz']==48)]
    b.plot(r['flow_L_min'],r['Tbase_max_C'],'o-',c=c,lw=2.2,label=tag)
a.set(xlabel='Distance from inlet (mm)',ylabel='Temperature (°C)',title='At 0.60 L/min',xlim=(0,180),xticks=np.arange(0,181,36),ylim=(24,42))
b.set(xlabel='Total flow (L/min)',ylabel='Peak base temperature (°C)',title='Effect of flow',xticks=r['flow_L_min'])
for a in ax:a.grid(axis='y',alpha=.24);a.legend(fontsize=10)
save('profiles')
np.savetxt('stations.csv',np.c_[x,x+.25,u['base'].max(axis=1),p['base'].max(axis=1),u['bulk'],p['bulk']],delimiter=',',header='centre_mm,east_face_mm,uniform_base_max_C,strip_base_max_C,uniform_bulk_C,strip_bulk_C',comments='')
f='lane.dat'
with open(f,'w') as stream:
    stream.write('TITLE="Repeated lane, total flow 0.60 L/min"\nVARIABLES="X" "Y" "Z" "Uniform_C" "Strip_C" "Water"\n')
    def zone(name,X,Y,Z,U,P,W):
        stream.write(f'ZONE T="{name}", I={X.shape[1]}, J={X.shape[0]}, DATAPACKING=POINT\n')
        np.savetxt(stream,np.column_stack([r.ravel() for r in [X,Y,Z,U,P,W]]),fmt='%.8g')
    X,Y=np.meshgrid(x,y)
    zone('Base surface mm',X,Y,X*0,u['base'].T,p['base'].T,X*0)
    Y,Z=np.meshgrid(y,z)
    for i in [143,179,191,215,359]:
        zone('Section %.2f mm'%x[i],np.full_like(Y,x[i]),Y,Z,u['T'][i],p['T'][i],p['water'])
with zipfile.ZipFile('lane.zip','w',compression=zipfile.ZIP_DEFLATED) as dst:dst.write(f)
R=np.genfromtxt('thermal_pod.csv',names=True,delimiter=',')
fig,(a,b)=plt.subplots(1,2,figsize=(11,4),layout='constrained')
for k,c,name in [(0,blue,'Linear'),(-1,green,'Direct PCHIP'),(3,red,'POD, 3 modes')]:
    r=R[R['rank_0linear_minus1pchip']==k]
    a.plot(r['flow_L_min'],r['peak_error_K']*1000,'o-' if k!=3 else 'x--',lw=2,color=c,label=name)
a.set(title='Six omitted flows',ylabel='Peak error (mK)',xlabel='Total flow (L/min)')
a.legend(fontsize=10);a.axhline(0,c='grey',lw=1)
ranks=np.arange(1,7)
M=[R[R['rank_0linear_minus1pchip']==k] for k in ranks]
b.plot(ranks,[1000*max(abs(r['peak_error_K'])) for r in M],'o-',color=red,label='Peak error')
b.plot(ranks,[1000*max(r['max_abs_K']) for r in M],'s-',color=blue,label='Local error')
b.set(title='Adding modes',xlabel='Number of modes',ylabel='Worst absolute error (mK)',xticks=ranks)
b.legend(fontsize=10)
for a in (a,b):a.grid(axis='y',alpha=.24)
save('surrogate')
