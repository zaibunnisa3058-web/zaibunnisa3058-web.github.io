"""Plot the final field and probe signals from the finest grid."""
import numpy as np
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Circle
from scipy.ndimage import distance_transform_edt
from PIL import Image

x,y,s,rho,u,v=np.loadtxt('30/field.csv',delimiter=',',skiprows=1).reshape(123,661,6).transpose(2,0,1)
dx=.1/30
# Replace solid samples with NaN before differentiating. Fill missing one cell
# stencils with the nearest available value for display. Mask the analytic circle.
def extend(a):
    return a[tuple(distance_transform_edt(np.isnan(a),return_distances=False,return_indices=True))]
ux,vy=np.where(s,np.nan,u),np.where(s,np.nan,v)
omega=extend(np.gradient(vy,dx,axis=1)-np.gradient(ux,dx,axis=0))
speed=np.hypot(u,v)
for mode,field,colors,levels in [
 ('vorticity',omega,['#07366e','#006caa','#00b4c3','#7edddc','#eff6ef','#ffdaa0','#ff994d','#ed4e30','#ad1439'],(-32,32)),
 ('speed',speed,['#18254a','#10377a','#006fb0','#00abbd','#75ddc4','#ffe47f','#ff9a3f','#f25630','#a91d33'],(0,2.24))]:
    fig=plt.figure(figsize=(12,5),dpi=160)
    a=fig.add_axes((0,0,1,1))
    a.set_axis_off()
    cmap=LinearSegmentedColormap.from_list(mode,colors,N=512)
    a.imshow(field,origin='lower',extent=(-dx/2,2.2+dx/2,0,.41),cmap=cmap,vmin=levels[0],vmax=levels[1],interpolation='bilinear')
    a.contour(x,y,field,levels=np.linspace(*levels,23),colors='#0b405a',alpha=.19,linewidths=.38,linestyles='solid')
    cut=303
    xx,yy=x[0,:cut],y[:,0]
    stream=a.streamplot(xx,yy,np.ma.masked_invalid(ux[:,:cut]),np.ma.masked_invalid(vy[:,:cut]),
                      density=(2.5,1.5),color='#113548',linewidth=.46,arrowsize=.55,minlength=.05,maxlength=6)
    stream.lines.set_alpha(.6)
    for art in a.patches: art.set_alpha(.6)
    a.add_patch(Circle((.2,.2),.05,facecolor='#f9fbfc',edgecolor='#10364e',lw=1.55,zorder=6))
    a.plot(.2,.2,marker='+',mew=.75,color='#7192a0',ms=8,zorder=7)
    a.set(xlim=(.012,.948),ylim=(.010,.400),aspect='equal')
    fig.canvas.draw()
    Image.fromarray(np.asarray(fig.canvas.buffer_rgba())).convert('RGB').save(mode+'.webp',quality=92)
    plt.close(fig)
t,p,q,_,_=np.loadtxt('30/trace.csv',delimiter=',',skiprows=1).T
fig,ax=plt.subplots(figsize=(10,3.8),layout="constrained")
for v,color,name in [(p,'#006d77','A   (0.50 m)'),(q,'#cc4a24','B   (0.80 m)')]:
    ax.plot(t,v,lw=1.9,label=name,color=color)
ax.set(xlim=(10,12),ylim=(-1.15,1.15),xlabel='Time (s)',ylabel='Transverse velocity (m/s)')
ax.spines[['right','top','bottom','left']].set_visible(False)
ax.grid(True,alpha=.22)
ax.legend(loc="lower right",ncol=2,frameon=False,bbox_to_anchor=(1,1))
fig.savefig('probes.png',dpi=160)

# Compare like lattice speeds, then identify the additional step size test.
summary=np.loadtxt('summary.csv',delimiter=',',skiprows=1,usecols=(1,9))
fig,ax=plt.subplots(figsize=(10,4.1),layout="constrained")
ax.plot(*summary[:3].T,'-o',ms=8,lw=2.2,color='#006d77',label='Lattice speed 0.04')
ax.scatter(*summary[-1],color='#cc4a24',marker='D',s=45,zorder=5,label='Lattice speed 0.025')
ax.axhline(.30188,ls='--',color='#203e56',label='FEATFLOW   0.30188')
ax.set(xlim=(7,33),ylim=(.3005,.3065),xticks=[10,20,30],xlabel='Grid intervals per diameter',ylabel='Strouhal number at A')
ax.spines[['right','top','bottom','left']].set_visible(False)
ax.grid(True,alpha=.2)
ax.legend(loc='upper right',frameon=False)
fig.savefig('grid.png',dpi=145)
