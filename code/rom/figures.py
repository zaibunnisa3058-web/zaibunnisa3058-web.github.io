"""Publication plots, order sweep and point data for Tecplot."""
import numpy as np,zipfile
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.ticker import ScalarFormatter
plt.rcParams.update({'font.size':11,'axes.spines.right':False,'axes.spines.top':False,'axes.titleweight':'bold','axes.labelcolor':'#243e55','text.color':'#142f47','axes.edgecolor':'#869ca7','legend.frameon':False,'figure.dpi':155})
blue,red,green='#1e599c','#be4526','#007372'
pal=LinearSegmentedColormap.from_list('div',['#103a76','#007abc','#47c1cb','#c7efea','#fafbf6','#ffdf9d','#ff9755','#d94130','#921636'])
def save(name):
    plt.savefig(name+'.png',bbox_inches='tight',pad_inches=.16)
    plt.close()
def read(name):return np.loadtxt(name+'.csv',delimiter=',',skiprows=1).T
def panel():return plt.subplots(1,2,figsize=(11,4.1),layout='constrained')
P=np.load('plots.npz')
E=read('errors')
F=read('spectrum')
T=read('trace_test')
fig,(a,b)=panel()
for k,c,marker,name in [(2,blue,'o-','POD projection'),(3,green,'s--','With sensors'),(5,red,'x-','DMD forecast')]:
    a.semilogy(E[0],100*E[k],marker,c=c,label=name,lw=1.8)
a.set(xticks=E[0],xlabel='Retained modes',title='Four seconds of test data',ylabel='Relative field error (%)',yticks=[.1,.5,1,5,10,30])
a.yaxis.set_major_formatter(ScalarFormatter())
a.legend(fontsize=10)
b.plot(T[0],100*T[4],lw=1.6,color=red)
b.set(xlim=(14,18),title='Forecast with eight modes',xlabel='Simulation time (s)',ylabel='Frame error (%)',ylim=(0,8))
for ax in (a,b):ax.grid(axis='y',alpha=.24)
save('errors')
fig,(a,b)=plt.subplots(2,1,figsize=(10,5),layout='constrained',height_ratios=[1.6,1])
a.plot(T[0],T[1],c=blue,lw=2.5,label='Simulation')
a.plot(T[0],T[2],c=red,ls='--',lw=1.8,label='Forecast')
a.set(ylabel='Fluctuation (m/s)',title='Transverse velocity at x = 0.800 m and y = 0.205 m',ylim=(-1.5,1.7))
a.legend(ncol=2,loc='upper center')
b.plot(T[0],T[2]-T[1],c=red)
b.set(xlabel='Simulation time (s)',ylabel='Difference (m/s)')
for ax in (a,b):ax.set_xlim(14,18);ax.grid(axis='y',alpha=.24)
save('signal')
fig,(a,b)=panel()
a.semilogy(F[0],F[1],'.-',c=blue,lw=2,label='All spectral modes')
a.semilogy(F[0],F[3],'x-',c=green,lw=1.2,label='Second mode')
for j in (6,12,18):a.annotate(str(int(F[0,j]))+' Hz',(F[0,j],F[1,j]),xytext=(6,2),textcoords='offset points',fontsize=10)
a.set(xlim=(0,15),ylim=(1e-12,2),title='Power by frequency',xlabel='Frequency (Hz)',ylabel='Spectral density (m²/s²/Hz)')
a.legend(fontsize=9,loc='lower left')
eig=read('eigenvalues')
v=eig[:,eig[0]==8]
theta=np.linspace(0,2*np.pi,501)
b.plot(np.cos(theta),np.sin(theta),c='#7d929f',ls='--',lw=1.5)
b.scatter(*v[1:3],c=red,s=42)
b.set(xlim=(-1.12,1.12),ylim=(-1.12,1.12),aspect='equal',title='DMD eigenvalues at rank 8',xlabel='Real part',ylabel='Imaginary part')
for x,y,hz in zip(v[1],v[2],v[4]):
    if hz>0:b.annotate(f'{hz:.2f} Hz',(x,y),xytext=(-66,-3),textcoords='offset points',fontsize=9)
for ax in (a,b):ax.grid(alpha=.23)
save('spectrum')
x,y=np.meshgrid(.3+np.arange(101)*.01,.005+np.arange(41)*.01)
ext=(.295,1.305,0,.410)
def mat(s):return s.reshape(41,101,2)[:,:,1]
fig,axes=plt.subplots(2,1,figsize=(9,6.5),layout='constrained')
for ax,m,hz in zip(axes,P['spod'],[3,6]):
    V=mat(m)
    im=ax.imshow(V.real/np.max(abs(V)),cmap=pal,vmin=-1,vmax=1,origin='lower',extent=ext)
    ax.set(ylabel='y (m)',title=f'{hz} Hz   /   first spectral mode')
axes[1].set_xlabel('x (m)')
fig.colorbar(im,ax=axes,shrink=.75,label='Normalized real part of transverse component')
save('spatial')
fig,(a,b)=panel()
V=mat(P['ref'][:,36])
a.imshow(V,origin='lower',extent=ext,cmap=pal,vmin=-1.2,vmax=1.2)
p=P['piv']//2
a.scatter(x.ravel()[p],y.ravel()[p],c='#122e44',s=52,edgecolor='white',lw=1.2)
a.set(xlabel='x (m)',ylabel='y (m)',title='Eight transverse velocity samples')
noise=read('noise')
b.plot(noise[0],100*noise[1],c=blue,lw=2,label='Analytical RMS error')
b.scatter(noise[0],100*noise[2],c=red,label='500 trials per level',zorder=4)
b.legend(fontsize=10)
b.set(title='Sensitivity to sensor noise',ylabel='Relative RMS error (%)',xlabel='Noise standard deviation (m/s)')
b.grid(axis='y',alpha=.24)
save('sensors')
with open('wake_modes.dat','w') as f:
    f.write('TITLE="Wake reduction at Re=100"\nVARIABLES="X" "Y" "V_ref" "V_DMD" "V_sensed" "Measured" "SPOD3_real" "SPOD3_imag" "SPOD6_real" "SPOD6_imag"\n')
    mask=np.zeros(x.size)
    mask[p]=1
    for i in (0,36,119,239):
        f.write(f'ZONE T="t = {14+i/60:.6f} s", I=101, J=41, DATAPACKING=POINT\n')
        vel=[mat(P[key][:,i]) for key in ('ref','pred','sensed')]
        modes=[s for m in P['spod'][:2] for s in (mat(m).real,mat(m).imag)]
        np.savetxt(f,np.column_stack([q.ravel() for q in [x,y,*vel,mask,*modes]]),fmt='%.9g')
with zipfile.ZipFile('wake_modes.zip','w',compression=zipfile.ZIP_DEFLATED) as f:f.write('wake_modes.dat')
