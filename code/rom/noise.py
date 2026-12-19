"""Propagate independent Gaussian errors through the linear sensor map."""
import numpy as np
model=np.load('model.npz')
P=np.load('plots.npz')
R=model['r']
B=P['ref']
piv=model['piv']
H=R[piv]
G=np.linalg.inv(H)
base=P['sensed']
np.testing.assert_allclose(base,R@G@B[piv],atol=1.e-12)
rng=np.random.default_rng(237)
rows=[]
for sigma in [0,.005,.01,.025,.05,.1]:
    # For orthonormal R, E||R H^-1 noise||^2 = nframes * variance * ||H^-1||_F^2.
    ratio=(np.linalg.norm(B-base)**2+B.shape[1]*sigma**2*np.linalg.norm(G)**2)/np.linalg.norm(B)**2
    E=R.T@(base-B)
    samples=[]
    norm0=np.linalg.norm(B-base)**2
    for k in range(500):
        dz=G@rng.normal(0,sigma,(len(piv),B.shape[1]))
        v=norm0+np.linalg.norm(dz)**2+2*np.sum(dz*E)
        samples.append(v)
        if k==0:np.testing.assert_allclose(v,np.linalg.norm(base+R@dz-B)**2)
    sim=np.sqrt(np.mean(samples))/np.linalg.norm(B)
    assert abs(sim-np.sqrt(ratio))<0.002
    rows.append([sigma,np.sqrt(ratio),sim])
np.savetxt('noise.csv',rows,delimiter=',',header='noise_std_m_s,predicted_relative_rms,monte_carlo_relative_rms',comments='')
print(np.asarray(rows))
