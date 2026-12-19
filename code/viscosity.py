"""Illustrate the power law normalized by the viscosity at a reference rate."""
import numpy as np
import matplotlib.pyplot as plt
r=np.geomspace(.25,4.,201)
fig,a=plt.subplots(figsize=(9,4.3),layout='constrained')
for n,c in [(.4,'#126497'),(1.,'#00726d'),(1.2,'#b44829')]:
    mu=r**(n-1)
    np.testing.assert_allclose(mu[100],1)
    a.plot(r,mu,color=c,label=f'n = {n:.1f}',lw=2.8)
    a.scatter([2],[2**(n-1)],color=c,s=42,zorder=3)
a.set(xscale='log',xlabel='Shear rate / reference rate',ylabel='Apparent viscosity / reference viscosity',xlim=(.25,4))
a.set_xticks([.25,.5,1,2,4],['0.25','0.5','1','2','4'])
a.minorticks_off()
a.grid(color='#dfebef')
a.spines[['right','top']].set_visible(False)
a.legend(frameon=False,ncol=3)
fig.savefig('viscosity.png',dpi=150)
