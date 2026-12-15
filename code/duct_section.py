"""Rectangular duct flow resolved on a two dimensional mesh.
Assume Newtonian water, constant properties and a fully developed steady
axial velocity. All solver inputs are in SI units. No slip on all walls.
"""
import csv
from pathlib import Path
import numpy as np
from scipy.fft import dstn, idstn
from cooling_network import height_study, energy_study

def velocity(width, height, length, pressure, nx, nz, viscosity=.00089):
    """Solve -Laplacian(u) = pressure / (viscosity * length).
    The type I sine transform diagonalizes the five point difference matrix.
    nx and nz count intervals, including the cells next to the walls.
    """
    dx,dz = width/nx,height/nz
    ax = (2*np.sin(np.pi*np.arange(1,nx)/(2*nx))/dx)**2
    az = (2*np.sin(np.pi*np.arange(1,nz)/(2*nz))/dz)**2
    rhs = np.full((nz-1,nx-1),pressure/(viscosity*length))
    coeff = dstn(rhs,type=1,norm='ortho')/(ax[None,:]+az[:,None])
    u = np.pad(idstn(coeff,type=1,norm='ortho'),1)
    # Composite trapezoidal integration. All boundary values are zero.
    flow = u.sum()*dx*dz*60000
    assert np.all(u>=0) and np.allclose(u,u[::-1,::-1])
    return u,flow

def independent_flow(width,height,length,pressure):
    """Double sine series, independent of the finite difference mesh."""
    m=np.arange(1,802,2,dtype=float)
    n=m[:,None]
    summand=1/(m*m*n*n*((m/width)**2+(n/height)**2))
    return 60000*64*width*height*pressure*summand.sum()/(np.pi**6*.00089*length)

def study(out):
    with (out/'section.csv').open('w',newline='') as f:
        table=csv.writer(f)
        table.writerow(['height_mm','x_intervals','z_intervals','pressure_Pa','series_L_min',
                        'numerical_L_min','relative_error_percent','max_velocity_m_s'])
        for reduction in [0,100]:
            flow,dp=height_study(reduction)
            h=.001-reduction*1e-6
            q=independent_flow(.002,h,.08,dp)
            np.testing.assert_allclose(q,flow[3],rtol=1e-7)
            last=np.inf
            for nx in (100,200,400):
                nz=round(nx*h/.002)
                u,integral=velocity(.002,h,.08,dp,nx,nz)
                error=abs(integral/flow[3]-1)*100
                assert error<last
                last=error
                table.writerow([h*1000,nx,nz,dp,flow[3],integral,error,u.max()])
            assert last < .01
    with (out/'energy.csv').open('w',newline='') as f:
        table=csv.writer(f)
        table.writerow(['total_L_min','channel_friction_Pa','Re','bulk_rise_K'])
        for q in [.3,.45,.6,.75,.9,1.05,1.2]:
            dp,rise=energy_study(q)
            area=.004*.003
            dh=2*.004*.003/(.004+.003)
            reynolds=997*(q/60000/6/area)*dh/.00089
            np.testing.assert_allclose(997*q/60000*4180*rise,120)
            np.testing.assert_allclose(independent_flow(.004,.003,.18,dp),q/6,rtol=1e-7)
            table.writerow([q,dp,reynolds,rise])
if __name__=='__main__':
    study(Path.cwd())
