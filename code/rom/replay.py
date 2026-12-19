"""Advance the stored model and verify a probe without rerunning the simulation."""
import numpy as np
model=np.load('model.npz')
U,G,q=model['W'],model['G'],model['last']
a=U.T@q
trace=np.loadtxt('trace_test.csv',delimiter=',',skiprows=1)
out=[]
for i in range(240):
    a=G@a
    velocity=(U@a).reshape(41,101,2)
    out.append(velocity[20,50,1])
np.testing.assert_allclose(out,trace[:,2],rtol=1.e-9,atol=1.e-10)
print('All 240 transverse probe forecasts match. Add the training mean for absolute velocities.')
