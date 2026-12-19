"""Example using the public cylinder calculation. Run after the optional cycle run."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
from matplotlib.colors import LinearSegmentedColormap
from PIL import Image
dat=np.stack([np.fromfile(Path('cycle')/f'frame{i}.bin',dtype=np.float64).reshape(123,303,2) for i in range(36)])
x,y=np.meshgrid(np.arange(303)/300,(np.arange(123)+.5)/300)
mask=(x-.2)**2+(y-.2)**2>.05**2
snaps=dat[:,mask,:].reshape(36,-1).T
A=snaps-snaps.mean(axis=1,keepdims=True)
u,s,vt=np.linalg.svd(A,full_matrices=False)
share=s**2/(s@s)
rem=np.sqrt(np.maximum(0,1-np.cumsum(share)))
for k in [1,2,4,8]:
    direct=np.linalg.norm(A-(u[:,:k]*s[:k])@vt[:k])/np.linalg.norm(A)
    np.testing.assert_allclose(direct,rem[k-1],atol=1e-10)
    print('Modes, squared fluctuation captured, relative residual:',k,share[:k].sum(),direct)
np.savetxt('modes.csv',np.c_[np.arange(1,37),s,share,np.cumsum(share),rem],
           delimiter=',',header='mode,singular_value,share,cumulative,relative_residual',comments='')
pal=LinearSegmentedColormap.from_list('modes',['#124279','#108ec0','#90dae0','#f6faf7','#ffd582','#ea5c38','#a71439'])
fig,axes=plt.subplots(2,1,figsize=(10,6.6),layout='constrained')
for k,a in enumerate(axes):
    v=np.full(mask.shape,np.nan)
    v[mask]=u[:,k].reshape(-1,2)[:,1]
    v*=np.sign(v.flat[np.nanargmax(np.abs(v))])
    v/=np.nanmax(abs(v))
    a.imshow(v,extent=(-1/600,302.5/300,0,.41),origin='lower',cmap=pal,vmin=-1,vmax=1)
    a.add_patch(Circle((.2,.2),.05,facecolor='white',edgecolor='#1b3a4c',lw=1.1))
    a.set(xlim=(0,1),ylim=(0,.41),ylabel='y (m)',title=f'Mode {k+1}     /     {share[k]:.2%} of squared velocity fluctuations')
    if k==1: a.set_xlabel('x (m)')
    if k==0:
        cover=pal((np.nan_to_num(v[::-1])+1)/2,bytes=True)[:,:,:3]
        Image.fromarray(cover).resize((1212,492)).save('mode.webp',quality=95)
cb=fig.colorbar(axes[0].images[0],ax=axes,shrink=.75)
cb.set_label('Transverse component / peak magnitude of this component')
fig.savefig('modes.png',dpi=145)
