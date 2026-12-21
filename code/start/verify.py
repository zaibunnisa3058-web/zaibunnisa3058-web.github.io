"""Independent checks on the shipped result tables and the archived OpenFOAM observations."""
from pathlib import Path
import numpy as np
import csv
r=Path('results')
lab=np.loadtxt('lab.csv',delimiter=',',skiprows=1)
assert np.array_equal(lab[:,0],[1,2,3,4,5,6,8,10,12])
assert np.array_equal(lab[:,1],[.36,.74,1.11,1.41,1.62,1.79,1.94,1.96,1.96])
rows=lambda k:list(csv.DictReader((r/(k+'.csv')).open()))
L=rows('lengths')
cases=list(L[0])[2:]
assert len(cases)==10
for i,row in enumerate(L):
    assert (float(row['t_star']),float(row['lab41']))==tuple(lab[i])
for k in cases:
    a=np.loadtxt(r/(k+'_axis.csv'),delimiter=',',skiprows=1)
    metrics=np.loadtxt(r/(k+'.csv'),delimiter=',',skiprows=1)
    for t,row in zip(lab[:,0],L):
        x,u=a[a[:,0]==t,1:].T
        # Reconstruct from last negative sample. The first positive sample must bracket one crossing.
        j=np.flatnonzero(u<0)[-1]
        assert np.all(u[j+1:]>=0) and np.all(np.diff(x)>0)
        x0=np.interp(0,u[j:j+2],x[j:j+2])
        assert abs((x0-.5)-float(row[k]))<1e-8 and abs(metrics[metrics[:,0]==t,1].item()-float(row[k]))<1e-8
    if k in ('a40','b40','a40half','b40half'):
        x,u=a[a[:,0]==2.7,1:].T
        e=np.loadtxt(r/'early.csv',delimiter=',',skiprows=1)
        assert np.allclose(np.interp(e[:,0],x,u),e[:,cases.index(k)+1],atol=1e-9)
        assert abs(np.interp(2.55,x,u)-float(metrics[metrics[:,0]==2.7,2].item()))<1e-8
for rec in rows('errors'):
    dif=np.array([float(p[rec['case']]) for p in L])-lab[:,1]
    assert abs(np.linalg.norm(dif)/3-float(rec['rms_D']))<1e-8
    assert abs(np.mean(abs(dif))-float(rec['mae_D']))<1e-8
    assert np.argmax(abs(dif))==8
for rec in rows('sensitivity'):
    dif=np.array([float(p[rec['case1']])-float(p[rec['case2']]) for p in L])
    assert abs(np.linalg.norm(dif)/3-float(rec['rms_delta_D']))<1e-8
    assert abs(np.max(abs(dif))-float(rec['max_delta_D']))<1e-8
    if rec['case2'].endswith('half'):
        assert np.max(abs(dif))<.005 and float(rec['abs_delta_u'])<.005
for rec in rows('checks'):
    assert int(rec['cells'])==(20736 if rec['case'].endswith('ref') else 9216)
    assert float(rec['max_Co'])<.5
    assert float(rec['max_flux_imbalance'])<1e-8
    assert float(rec['max_final_local_continuity'])<1e-8
    assert abs(int(rec['steps'])*float(rec['dt_star'])-12)<1.e-7
if Path('observations.npz').exists():
    with np.load('observations.npz') as snap:
        assert np.array_equal(snap['times'],lab[:,0])
        assert snap['velocity'].shape==(9,9216,2)
        assert np.isfinite(snap['velocity']).all()
        for i,(t,_) in enumerate(lab):
            a=np.loadtxt(r/'a41_axis.csv',delimiter=',',skiprows=1)
            x,u=a[a[:,0]==t,1:].T
            assert np.allclose(snap['velocity'][i,snap['axis_cells'][:len(x)],0],u,rtol=1e-9)
print('Verified 90 wake lengths, four early profiles, error scores, sensitivity and solver checks.')
