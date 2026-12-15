"""Two stiffness examples. Run with Python 3, NumPy and SciPy.
The rail and arm are idealisations. They do not establish a load rating.
"""
from pathlib import Path
import csv
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve

def rail(elements):
    """Euler Bernoulli beam in SI units, displacement positive down."""
    if elements < 4 or elements % 4:
        raise ValueError("Use a multiple of four elements so that the loads lie on nodes.")
    L, E = 1.2, 200e9
    I = (.04*.08**3 - .032*.072**3)/12
    a, P = .3, 500.
    h = L/elements
    k = E*I/h**3*np.array([[12,6*h,-12,6*h], [6*h,4*h*h,-6*h,2*h*h],
                            [-12,-6*h,12,-6*h], [6*h,2*h*h,-6*h,4*h*h]])
    size = 2*(elements+1)
    K = np.zeros((size,size))
    for j in range(0,2*elements,2):
        K[j:j+4,j:j+4] += k
    f = np.zeros(size)
    f[[elements//2,3*elements//2]] = P
    supports = [0,2*elements]
    free = np.setdiff1d(np.arange(size), supports)
    d = np.zeros(size)
    d[free] = np.linalg.solve(K[np.ix_(free,free)],f[free])
    np.testing.assert_allclose((K@d-f)[supports],[-P,-P],rtol=1e-7)
    exact = P*a*(3*L**2-4*a**2)/(24*E*I)
    np.testing.assert_allclose(d[elements],exact,rtol=1e-7)
    return np.linspace(0,L,elements+1), d[::2]*1000, exact*1000

def arm(nx, nz):
    """Constant strain triangles, plane stress. Units of N, mm and MPa."""
    E,nu,thickness = 200000., .30, 50.
    D = E/(1-nu**2)*np.array([[1,nu,0],[nu,1,0],[0,0,(1-nu)/2]])
    x,z = np.meshgrid(np.linspace(0,140,nx+1),np.linspace(0,8,nz+1))
    points = np.column_stack((x.ravel(),z.ravel()))
    ids = np.arange(len(points)).reshape(nz+1,nx+1)
    lo = ids[:-1,:-1].ravel()
    tri = np.vstack([np.column_stack((lo,lo+1,lo+nx+2)),
                     np.column_stack((lo,lo+nx+2,lo+nx+1))])
    verts = points[tri]
    affine = np.concatenate((np.ones((*tri.shape,1)),verts),axis=2)
    area = np.linalg.det(affine)/2
    assert np.all(area > 0) and np.isclose(area.sum(),140*8)
    g = np.linalg.inv(affine)[:,1:,:]
    B = np.zeros((len(tri),3,6))
    B[:,0,::2],B[:,1,1::2] = g[:,0],g[:,1]
    B[:,2,::2],B[:,2,1::2] = g[:,1],g[:,0]
    k = thickness*area[:,None,None]*(B.transpose(0,2,1)@D@B)
    dof = np.stack((2*tri,2*tri+1),axis=-1).reshape(-1,6)
    ix,jx = np.repeat(dof,6,axis=1), np.tile(dof,(1,6))
    K = coo_matrix((k.ravel(),(ix.ravel(),jx.ravel())),shape=(2*len(points),)*2).tocsr()
    # Uniform traction on the free end. End nodes get half the interior load.
    weights = np.ones(nz+1)
    weights[[0,-1]] = .5
    right = 2*ids[:,-1]+1
    f = np.zeros(K.shape[0])
    f[right] = -400*weights/weights.sum()
    left = ids[:,0]
    free = np.setdiff1d(np.arange(len(f)),np.r_[2*left,2*left+1])
    u = np.zeros_like(f)
    u[free] = spsolve(K[free][:,free],f[free])
    reactions = K@u-f
    force = reactions[2*left+1].sum()
    moment = -((points[left,1]-4)@reactions[2*left])
    np.testing.assert_allclose([force,moment],[400,56000],rtol=2e-6)
    tip = -np.average(u[right],weights=weights)
    stress = np.einsum('ij,njk,nk->ni',D,B,u[dof])
    sx,sz,tau = stress.T
    vm = np.sqrt(sx*sx+sz*sz-sx*sz+3*tau*tau)
    return points,tri,u.reshape(-1,2),vm,tip,force,moment

def study(out):
    with (out/'rail.csv').open('w',newline='') as f:
        table = csv.writer(f)
        table.writerow(['elements','midspan_mm','closed_form_mm'])
        for n in [4,8,16,32,64]:
            x,d,ref = rail(n)
            table.writerow([n,d[n//2],ref])
    with (out/'arm.csv').open('w',newline='') as f:
        table = csv.writer(f)
        table.writerow(['nx','nz','triangles','mean_tip_mm','reaction_N','moment_Nmm','error_vs_beam_percent'])
        beam = 400*140**3/(3*200000*(50*8**3/12))
        for n in [4,8,16,32,64]:
            p,t,u,v,tip,force,moment = arm(5*n,n)
            table.writerow([5*n,n,len(t),tip,force,moment,100*abs(tip/beam-1)])
    print('Last tip displacement:',tip,'mm. Beam reference:',beam,'mm.')

if __name__ == '__main__':
    study(Path.cwd())
