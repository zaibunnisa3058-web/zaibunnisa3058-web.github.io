"""Run after generating the cooling and structural examples in this folder."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import numpy as np
from structural import arm, rail
from cooling_network import height_study, energy_study
from duct_section import velocity

def write(key,labels,zones):
    with open(key+'.dat','w') as f:
        f.write('TITLE="'+key+'"\nVARIABLES='+' '.join('"'+label+'"' for label in labels.split())+'\n')
        for title,dims,values,faces in zones:
            f.write('ZONE T="'+title+'", '+dims+', DATAPACKING=POINT\n')
            np.savetxt(f,values,fmt='%.9g')
            if faces is not None:
                np.savetxt(f,faces+1,fmt='%d')
    with ZipFile(key+'.zip','w',compression=ZIP_DEFLATED,compresslevel=9) as z:
        z.write(key+'.dat')

def duct(d):
    h=.001-d*1e-6
    flow,dp=height_study(d)
    u,q=velocity(.002,h,.08,dp,400,round(h/.000005))
    ny,nx=u.shape
    x,y=np.meshgrid(np.arange(nx)*.005,np.arange(ny)*.005)
    return str(1000-d)+' um',f'I={nx}, J={ny}',np.array([x.ravel(),y.ravel(),u.ravel()]).T,None
write('channel','X_mm Y_mm AxialSpeed_m_s',[duct(0),duct(100)])
p,t,u,vm,*_=arm(320,64)
# Von Mises stress is element constant. Export nodal displacements only to
# avoid presenting a smoothed nodal stress as a computed element value.
write('arm','X_mm Y_mm Ux_mm Uy_mm Magnitude_mm',[('Plane stress',
    f'N={len(p)}, E={len(t)}, ZONETYPE=FETRIANGLE',np.c_[p,u,np.linalg.norm(u,axis=1)],t)])
x,d,_=rail(64)
# Interpolate the Euler Bernoulli displacement uniformly across the rail
# depth. Axial bending stress on the side wall uses the ideal section I.
I=(.04*.08**3-.032*.072**3)/12
xx,zz=np.meshgrid(x,np.linspace(-.04,.04,17))
bending=500*np.minimum(np.minimum(xx,1.2-xx),.3)
write('rail','X_m Y_m Downward_mm Moment_Nm Axial_MPa',[('Beam side wall','I=65, J=17',
     np.stack([xx,zz,np.broadcast_to(d,xx.shape),bending,-bending*zz/I/1e6],axis=-1).reshape(-1,5),None)])
q=np.linspace(.3,1.2,121)
flow,load=np.meshgrid(q,np.linspace(60,180,61))
dp,dt=np.array([energy_study(a) for a in q]).T
rise=load*dt/120
assert np.allclose((flow/60000)*997*4180*rise,load)
write('energy','X_Flow_L_min Y_Load_W Friction_Pa BulkRise_K',[('Operating map','I=121, J=61',
    np.stack([flow,load,np.broadcast_to(dp,flow.shape),rise],axis=-1).reshape(-1,4),None)])
