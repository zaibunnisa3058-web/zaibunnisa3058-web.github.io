"""Steady thermal model of one repeated cooling lane. SI units.
Face based finite volumes. Schur reduction removes the interior of each solid slice.
Run with OPENBLAS_NUM_THREADS=1 python solve.py from this directory.
"""
from pathlib import Path
import csv, time, argparse
import numpy as np
import scipy.sparse as sp
from scipy.sparse.linalg import splu, gmres, LinearOperator
from scipy.fft import dct, idct
from scipy.linalg import cho_factor, cho_solve

L,W,H=.180,.014,.012
b,a=.004,.003
rho,cp,kf,ks,mu=997.,4180.,.60,180.,.00089
Tin,heat=25.,20.                    # reference temperature and watts per lane
def profile(d, q, M=401):
    """Double sine solution of -mu Laplacian(u)=1 Pa/m, integrated over cells."""
    odd=np.arange(1,M+1,2,dtype=float)
    def basis(length,half=False):
        n=round(length/d)
        centres=(np.arange(n//2 if half else n)+.5)*d
        return np.sin(np.outer(centres,odd)*np.pi/length)*np.sinc(.5*d*odd/length)
    m,n=odd[:,None],odd[None,:]
    A=16/(mu*np.pi**4*m*n*((m/a)**2+(n/b)**2))
    u=basis(a)@A@basis(b,True).T
    assert u.min()>0
    q_unit=2*u.sum()*d*d
    # Independent single series for the volume conductance per unit pressure gradient
    ref=b*a**3/(12*mu)*(1-192*a/(np.pi**5*b)*np.sum(np.tanh(odd*np.pi*b/(2*a))/odd**5))
    assert abs(q_unit/ref-1)<1e-6
    return u*q/q_unit,L*q/ref

def operators(n,nx):
    """Half pitch y=0..7 mm. Physical channel centre is y=7 mm. z=0 is heated."""
    d=.001/n
    dx=L/nx
    nz,ny=12*n,7*n
    nf=6*n*n
    tag=np.zeros((nz,ny),bool)
    tag[6*n:9*n,5*n:]=True
    ns=(~tag).sum()
    idx=np.empty(tag.shape,int)
    idx[tag]=np.arange(nf)+ns
    idx[~tag]=np.arange(ns)
    I,J=np.concatenate([np.stack([p[:,:-1].ravel(),p[:,1:].ravel()]) for p in (idx,idx.T)],axis=1)
    def lap(ij,nodes,k):
        i,j=ij
        w=np.full_like(i,k*dx,dtype=float)
        return sp.coo_matrix((np.r_[w,w,-w,-w],(np.r_[i,j,i,j],np.r_[i,j,j,i])),shape=(nodes,nodes)).tocsc()
    ss=(I<ns)&(J<ns)
    ff=(I>=ns)&(J>=ns)
    sf=~(ss|ff)
    si=np.minimum(I[sf],J[sf])
    fi=np.maximum(I[sf],J[sf])-ns
    nc=len(fi)
    h=dx*2/(1/kf+1/ks)
    S=lap((I[ss],J[ss]),ns,ks)+sp.diags(h*np.bincount(si,minlength=ns),format='csc')
    F=lap((I[ff]-ns,J[ff]-ns),nf,kf)+sp.diags(h*np.bincount(fi,minlength=nf),format='csc')
    assert nc==7*n and len(set(si))==nc
    return S,F,tag,si,fi,h,dx,d

def solve(n,nx,flows=(.6,),save=False,surfaces=None):
    assert nx%5==0 and n>0
    S,F,tag,si,fi,h,dx,d=operators(n,nx)
    ns,nf,nc=S.shape[0],F.shape[0],len(fi)
    # Flux per cell on the underside, W per half lane. Pad boundaries coincide with faces.
    x=(np.arange(nx)+.5)*dx
    bottom=np.arange(7*n)
    load=np.stack([np.ones(nx),((x>.072)&(x<.108)).astype(float)],axis=1)
    load=load/np.sum(load,axis=0)*heat/(2*len(bottom))
    coeff=dct(load,axis=0,norm='ortho')
    I=sp.eye(ns,format='csc')
    lam=ks*d*d/dx*4*np.sin(np.pi*np.arange(nx)/(2*nx))**2
    def factor(j):
        return splu(S+lam[j]*I,permc_spec='MMD_AT_PLUS_A',diag_pivot_thresh=0.)
    rhs=np.zeros((ns,nc+1),order='F')
    rhs[si,np.arange(nc)]=h
    rhs[bottom,-1]=1.
    M=np.empty((nx,nc,nc))
    B=np.empty((nx,nc))
    for j in range(nx):
        c=factor(j).solve(rhs)[si]
        M[j],B[j]=c[:,:-1],c[:,-1]
    def interface(V):
        return idct(np.einsum('ijk,ik->ij',M,dct(V,axis=0,norm='ortho')),axis=0,norm='ortho')
    cases=[]
    for flow in flows:
        q=flow/60000/6
        v,dp=profile(d,q)
        rate=rho*cp*v.ravel()*d*d
        assert abs(rate.sum()*2-rho*cp*q)<1e-9
        C=cho_factor(F.toarray()+np.diag(rate))
        P=cho_solve(C,np.diag(rate))
        R=cho_solve(C,h*np.eye(nf)[:,fi])
        def march(Ts):
            Tf=Ts@R.T
            for t in range(1,nx):
                Tf[t]+=P@Tf[t-1]
            return Tf
        def LHS(z):
            V=z.reshape(nx,nc)
            return (V-interface(march(V)[:,fi])).ravel()
        A=LinearOperator((nx*nc,nx*nc),matvec=LHS,dtype=float)
        for j,key in enumerate(('uniform','pad')):
            rhsB=idct(B*coeff[:,j,None],axis=0,norm='ortho')
            residuals=[]
            z,err=gmres(A,rhsB.ravel(),rtol=2e-11,atol=0.,restart=60,maxiter=30,
                         callback=residuals.append,callback_type='pr_norm')
            assert err==0
            fluid=march(z.reshape(nx,nc))
            cases.append((flow,q,v,dp,rate,key,j,len(residuals),fluid))
    # Back substitute each cosine mode. Use the complete fields to check the balances.
    inlet=np.stack([f[:,fi] for *_,f in cases],axis=2)
    modes=dct(inlet,axis=0,norm='ortho')
    solids=np.empty((nx,ns,len(cases)))
    for j in range(nx):
        right=np.zeros((ns,len(cases)),order='F')
        right[bottom]=np.tile(coeff[j],len(flows))
        right[si]=h*modes[j]
        solids[j]=factor(j).solve(right)
    solids=idct(solids,axis=0,norm='ortho',overwrite_x=True)
    for i,(flow,q,v,dp,rate,key,j,iterations,Tf) in enumerate(cases):
        Ts=solids[:,:,i]
        rf=(F@Tf.T).T+rate*np.diff(Tf,axis=0,prepend=np.zeros((1,nf)))
        rs=(S@Ts.T).T
        ax=ks*d*d/dx*np.diff(Ts,axis=0)
        rs[1:]+=ax
        rs[:-1]-=ax
        rs[:,si]-=h*Tf[:,fi]
        rs[:,bottom]-=load[:,j,None]
        # Corner fluid cells have two different interface faces.
        for l in range(nc):
            rf[:,fi[l]]-=h*Ts[:,si[l]]
        fluid_heat=2*Tf[-1]@rate
        transfer=2*h*(Ts[:,si]-Tf[:,fi]).sum()
        qerr=abs(fluid_heat-heat)/heat
        qface=abs(transfer-heat)/heat
        residual=max(abs(rf).max(),abs(rs).max())
        assert max(qerr,qface)<1.e-6 and residual<1.e-7
        Tbase=Tin+Ts[:,bottom]+load[:,j,None]/(2*ks*dx)
        Tbulk=Tin+(Tf@rate)/rate.sum()
        hottest=np.unravel_index(Tbase.argmax(),Tbase.shape)
        assert abs(Tbulk[-1]-Tin-heat/(rho*q*cp))<1.e-5
        row=dict(shape=key,flow_L_min=flow,nx=nx,ny_half=tag.shape[1],nz=tag.shape[0],
          solved_cells=nx*tag.size,dx_mm=dx*1000,cross_mm=d*1000,
          Tbulk_out_C=Tbulk[-1],Tbase_max_C=Tbase.max(),Tbase_mean_C=Tbase.mean(),
          peak_x_mm=1000*x[hottest[0]],peak_y_half_mm=(hottest[1]+.5)*d*1000,
          thermal_K_W=(Tbase.max()-Tin)/(heat*6),dp_Pa=dp,heat_to_water_W_lane=fluid_heat,
          interface_heat_W_lane=transfer,heat_error_pct=100*qerr,max_cell_residual_W=residual,
          iterations=iterations)
        print(n,nx,flow,key,'peak %.6f C, outlet %.6f C, balance %.3g %%, iterations %d'%(
             row['Tbase_max_C'],Tbulk[-1],100*qerr,iterations),flush=True)
        if save and flow==.60:
            field=np.zeros((nx,*tag.shape))
            field[:,tag]=Tf
            field[:,~tag]=Ts
            # Output in mm and Celsius. Mirror the computed half about y=7 mm.
            def mirror(arr):return np.concatenate((arr,arr[...,::-1]),axis=-1)
            path=Path('fields')
            path.mkdir(exist_ok=True)
            np.savez_compressed(path/(key+'.npz'),T=Tin+mirror(field),base=mirror(Tbase),
                x=x*1000,y=(np.arange(14*n)+.5)/n,z=(np.arange(12*n)+.5)/n,
                bulk=Tbulk,water=mirror(tag),velocity=mirror(v))
        if surfaces is not None and key=="pad":
            surfaces.append(np.concatenate((Tbase,Tbase[:,::-1]),axis=1))
        yield row

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--quick',action='store_true')
    opt=ap.parse_args()
    specs=[(2,90,[.6]),(4,180,[.6]),(4,360,[.30,.45,.60,.75,.90,1.05,1.20]),(8,360,[.60])]
    if opt.quick:specs=specs[:1]
    start=time.perf_counter()
    with open('quick.csv' if opt.quick else 'summary.csv','w',newline='') as f:
        writer=None
        for n,nx,flows in specs:
            for result in solve(n,nx,flows,save=(n==8)):
                if writer is None:
                    writer=csv.DictWriter(f,fieldnames=list(result))
                    writer.writeheader()
                writer.writerow(result)
                f.flush()
            print('Elapsed seconds',round(time.perf_counter()-start,2),flush=True)
