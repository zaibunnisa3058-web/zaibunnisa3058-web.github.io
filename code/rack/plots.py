"""Tolerance study. Run in the same directory as the design CSV files."""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
import zipfile
plt.rcParams.update({'font.size':11,'axes.spines.right':False,'axes.spines.top':False,'axes.titleweight':'bold','axes.labelcolor':'#243e55','text.color':'#142f47','axes.edgecolor':'#869ca7','legend.frameon':False,'figure.dpi':160})
blue,red,green='#1e599c','#bd4524','#007372'
def read(name):return np.loadtxt(name+'.csv',delimiter=',',skiprows=1).T
def save(name):plt.savefig(name+'.png',bbox_inches='tight',pad_inches=.16);plt.close()
X=read('tradeoff')
w,h,p=[X[i].reshape(61,61).T for i in [0,1,6]]
fig,(a,b)=plt.subplots(1,2,figsize=(11,4.25),layout='constrained')
m=a.contourf(w,h,p,levels=np.arange(88,101),cmap='viridis',extend='min')
a.contour(w,h,p,levels=[95],colors='white',linewidths=2)
for t,x,y in [('A',50,50),('B',30,20)]:
    a.scatter(x,y,c='#122d42',edgecolor='white',s=72)
    a.text(x+2,y+1,t,color='white',weight='bold',fontsize=12)
a.set(xlabel='Width half tolerance (µm)',ylabel='Depth half tolerance (µm)',title='Lowest branch share')
fig.colorbar(m,ax=a,shrink=.85,label='Share of equal flow (%)')
D=read('header')
b.plot(D[0],D[5],lw=2.5,color=blue)
b.axhline(95,ls='--',color=red)
b.scatter(.26891758,95,color=red,zorder=3)
b.annotate('0.269 Pa',(.26891758,95),(.7,95.44),arrowprops=dict(arrowstyle='->',color=red),color=red,weight='bold')
b.set(xlim=(0,3),ylim=(90.5,96),xlabel='Pressure deficit at channel 4 (Pa)',ylabel='Share of equal flow (%)',title='Revision B with uneven supply')
b.grid(axis='y',alpha=.23)
save('allocation')
I=np.genfromtxt('inspection.csv',delimiter=',',skip_header=1,usecols=range(7))
fig,(a,b)=plt.subplots(1,2,figsize=(10.7,4.3),layout='constrained')
a.add_patch(Circle((0,0),80,fc='#e7f5f3',ec=green,lw=1.5))
a.axhline(0,lw=.8,color='#94b4bf');a.axvline(0,lw=.8,color='#94b4bf')
for k,x,y,u,v,d,E in I:
    dx,dy=(u-x)*1e3,(v-y)*1e3;col=green if E<=.16 else red
    a.scatter(dx,dy,s=40,color=col,zorder=3)
    a.annotate(f'H{int(k)}',(dx,dy),xytext=(6,3),textcoords='offset points',color=col,weight='bold',fontsize=9)
    b.barh(int(k),E*1000,color=col)
a.set(xlim=(-100,100),ylim=(-100,100),xlabel='X offset (µm)',ylabel='Y offset (µm)',aspect='equal',title='Axis offsets from basic location')
b.axvline(160,color=red,ls='--',lw=1.8)
b.set(yticks=range(1,9),yticklabels=['H'+str(i) for i in range(1,9)],xlim=(0,185),xlabel='Diametral position error (µm)',title='Proposed position limit of 160 µm')
b.invert_yaxis()
save('pattern')
with open('allocation.dat','w') as f:
    f.write('TITLE="DC01 dimensional sweep"\nVARIABLES="X" "Y" "Share_pct" "MaxLoss_Pa" "BulkRise_K"\nZONE T="Half tolerances in micrometres", I=61,J=61,DATAPACKING=POINT\n')
    np.savetxt(f,np.stack([v.reshape(61,61).T.ravel() for v in X[[0,1,6,5,7]]],axis=1),fmt='%.10g')
with zipfile.ZipFile('allocation.zip','w',compression=zipfile.ZIP_DEFLATED) as z:z.write('allocation.dat')
