"""Build the coupled operator directly and compare with the reduced solver.
The direct solve uses a small mesh, so this tests implementation, not accuracy.
"""
import numpy as np
import scipy.sparse as sp
from scipy.sparse.linalg import spsolve
from solve import solve,operators,profile,rho,cp,ks,Tin,heat
def check(n=1,m=30):
    S,F,tag,si,fi,h,dx,d=operators(n,m)
    ns,nf=len(np.where(~tag)[0]),tag.sum()
    v,dp=profile(d,.6/60000/6)
    C=sp.coo_matrix((-h*np.ones(len(si)),(si,fi)),shape=(ns,nf))
    D=sp.diags([-1.,1.],[-1,0],shape=(m,m))
    K=sp.kron(sp.eye(m),sp.bmat([[S,C],[C.T,F]]))
    K+=sp.kron(D.tocsr()[1:].T@D.tocsr()[1:],sp.diags(np.r_[np.full(ns,ks*d*d/dx),np.zeros(nf)]))
    K+=sp.kron(D,sp.diags(np.r_[np.zeros(ns),rho*cp*v.ravel()*d*d]))
    for r in solve(n,m):
        f=np.zeros((m,ns+nf))
        use=slice(None) if r['shape']=='uniform' else slice(2*m//5,3*m//5)
        f[use,:7*n]=1.
        f*=heat/2/f.sum()
        T=spsolve(K.tocsc(),f.ravel()).reshape(f.shape)
        base=Tin+T[:,:7*n]+f[:,:7*n]/(2*ks*dx)
        out=Tin+np.average(T[-1,ns:],weights=v.ravel())
        np.testing.assert_allclose([base.max(),base.mean(),out],[r['Tbase_max_C'],r['Tbase_mean_C'],r['Tbulk_out_C']],rtol=0,atol=1e-7)
        print('Direct versus reduced peak difference (K)',abs(base.max()-r['Tbase_max_C']))
if __name__=='__main__':check()
