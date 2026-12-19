"""Read calculated stresses, corner cases and mesh data. Every coordinate is in mm."""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import zipfile
plt.rcParams.update({'font.size':11,'axes.spines.right':False,'axes.spines.top':False,'axes.titleweight':'bold','axes.labelcolor':'#243e55','text.color':'#142f47','axes.edgecolor':'#869ca7','legend.frameon':False,'figure.dpi':155})
blue,red,green='#1e599c','#bd4524','#007372'
def read(name):return np.genfromtxt(name+'.csv',delimiter=',',names=True,dtype=None,encoding='utf-8')
def save(name):plt.savefig(name+'.png',bbox_inches='tight',pad_inches=.16);plt.close()
T=read('stress')
fig,(a,b)=plt.subplots(1,2,figsize=(10.6,4.45),layout='constrained')
theta=np.linspace(0,2*np.pi,145)
with open('section.dat','w') as f:
    f.write('TITLE="WR01 cold midpoint, axisymmetric plane stress"\nVARIABLES="X" "Y" "U_um" "Radial_MPa" "Hoop_MPa"\n')
    for kind in ('ring','hub'):
        z=T[T['part']==kind][::4]
        R,V=np.meshgrid(z['fitted_r_mm'],theta)
        fields=[np.broadcast_to(z[n],R.shape) for n in ['elastic_u_um','radial_MPa','hoop_MPa']]
        x,y=R*np.cos(V),R*np.sin(V)
        f.write(f'ZONE T="{kind}", I={R.shape[1]}, J={R.shape[0]}, DATAPACKING=POINT\n')
        np.savetxt(f,np.column_stack([q.ravel() for q in [x,y,*fields]]),fmt='%.9g')
        m=a.contourf(x,y,fields[2],levels=np.linspace(-90,40,27),cmap='RdBu_r')
        b.plot(z['fitted_r_mm'],z['hoop_MPa'],color=red,lw=2.4,label='Hoop' if kind=='ring' else None)
        b.plot(z['fitted_r_mm'],z['radial_MPa'],color=blue,lw=2.2,label='Radial' if kind=='ring' else None)
a.set(title='Fitted section at 20 °C',aspect='equal',xlabel='x (mm)',ylabel='y (mm)')
fig.colorbar(m,ax=a,shrink=.78,label='Hoop stress (MPa)')
b.axvline(25.008801,color='#5f7e8b',lw=1,ls='--')
b.axhline(0,color='#8091ab',lw=.8)
b.legend(loc='lower right')
b.set(xlabel='Fitted radius (mm)',ylabel='Stress (MPa)',title='Stress in the ring and housing')
save('stress')
with zipfile.ZipFile('section.zip','w',compression=zipfile.ZIP_DEFLATED) as z:z.write('section.dat')
fig,(a,b)=plt.subplots(1,2,figsize=(11,4.3),layout='constrained')
T=read('corners')
for k,col in zip('ABC',[red,green,blue]):
    z=T[T['rev']==k]
    a.scatter(z['local_gap_um'],z['eccentric_L_min'],s=36,alpha=.67,color=col,edgecolor='white',lw=.3,label='Option '+k)
a.axhline(.35,ls='--',color=red);a.axvline(30,ls='--',color=red)
a.set(xlabel='Local gap (µm)',ylabel='Estimated leakage (L/min)',title='Size limits and two thermal states',xlim=(19,77),ylim=(0,.51))
a.legend(fontsize=9,loc='upper left',ncol=3,bbox_to_anchor=(.153,1),columnspacing=.8,handletextpad=.25)
R=read('mesh')
b.loglog(R['elements_per_body'],R['relative_diff_pct'],'o-',lw=2,color=green)
b.set(xlabel='Radial elements per part',ylabel='Contact pressure difference (%)',title='Finite elements compared with Lamé')
b.set_xticks([4,8,16,32,64,128],labels=['4','8','16','32','64','128'])
b.grid(axis='y',alpha=.25)
save('limits')
