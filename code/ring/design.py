"""WR01. Axisymmetric shrink fit and static annulus calculation. mm, N and MPa.
All size limits and screening targets are assumptions for the worked example.
"""
from itertools import product
import csv,math
import numpy as np
from scipy.sparse import diags
from scipy.sparse.linalg import spsolve
from decimal import Decimal,localcontext
E1,nu1,al1=110000.,.34,18e-6    # illustrative bronze
E2,nu2,al2=200000.,.30,12e-6    # illustrative steel
offset=.020                     # mm, assumed eccentricity
drop=20000.                     # Pa
def write(name,columns,data):
    with open(name,'w',newline='') as stream:
        wr=csv.writer(stream)
        wr.writerow(columns.split())
        wr.writerows(data)
def inputs(rev):
    bore,land,tol={'A':(40.020,39.850,.010),'B':(40.015,39.835,.005),'C':(40.020,39.830,.010)}[rev]
    return [(40.,bore),(50.040,50.055),(50.,50.015),(79.9,80.1),(land-tol,land+tol),(29.95,30.05)]
def nominal(rev='B'):return np.mean(inputs(rev),axis=1)
def cylinder(r,ri,ro,pi,po,E,nu):
    A=(pi*ri**2-po*ro**2)/(ro**2-ri**2)
    B=ri**2*ro**2*(pi-po)/(ro**2-ri**2)
    radial=A-B/r**2
    hoop=A+B/r**2
    u=((1-nu)*A*r+(1+nu)*B/r)/E
    return u,radial,hoop
def annulus(outer,inner,length,mu):
    # Exact concentric solution. Use guarded precision because the gap is small.
    with localcontext() as ctx:
        ctx.prec=45
        R,r,L=map(lambda x:Decimal(str(x))/1000,[outer,inner,length])
        expr=R**4-r**4-(R**2-r**2)**2/(R/r).ln()
        return float(expr)*math.pi*drop/(8*mu*float(L))*60000
def evaluate(dim,warm):
    a,b,d,c,s,length=dim/np.array([2.,2.,2.,2.,2.,1.])
    temp1,temp2,temps=20.*warm,20.*warm,40.*warm # temperature differences from 20 C
    delta=b*(1+al1*temp1)-d*(1+al2*temp2)
    ub=cylinder(b,a,b,0,1,E1,nu1)[0]
    ud=cylinder(d,d,c,1,0,E2,nu2)[0]
    p=delta/(ud-ub)
    assert p>0
    outer=a*(1+al1*temp1)+cylinder(a,a,b,0,p,E1,nu1)[0]
    inner=s*(1+al2*temps)
    np.testing.assert_allclose(b*(1+al1*temp1)+ub*p,d*(1+al2*temp2)+ud*p,atol=2e-12,rtol=0)
    gap=outer-inner
    assert gap>offset
    mu,rho=[(.001002,998.2),(.000653,992.2)][int(warm)]
    exact=annulus(outer,inner,length,mu)
    thin=math.pi*((outer+inner)/1000)*(gap/1000)**3*drop/(12*mu*length/1000)*60000
    # Parallel slot approximation, integrated over the circumference.
    ecc=thin*(1+1.5*(offset/gap)**2)
    angles=2*math.pi*np.arange(256)/256
    np.testing.assert_allclose(ecc,thin*np.mean((1+(offset/gap)*np.cos(angles))**3),rtol=1e-12)
    assert abs(thin/exact-1)<1.e-5
    high=(gap+offset)*.001
    Re=rho*drop*high**3/(6*mu**2*length*.001)
    peak=abs(cylinder(a,a,b,0,p,E1,nu1)[2])
    return [delta*2*1000,p,outer*2,1000*gap,1000*(gap-offset),exact,thin,ecc,Re,peak]
def fem(ri,ro,pi,po,E,nu,n):
    """Radial linear elements. Plane stress. Unit thickness, per radian."""
    x=np.linspace(ri,ro,n+1); dr=(ro-ri)/n
    K=np.zeros((n,2,2));D=E/(1-nu**2)*np.array([[1.,nu],[nu,1.]])
    pts,wts=np.polynomial.legendre.leggauss(3)
    for g,w in zip(pts,wts):
        N=np.array([1-g,1+g])/2
        r=x[:-1]+dr*N[1]
        B=np.zeros_like(K)
        B[:,0]=np.array([-1,1])/dr
        B[:,1]=N/r[:,None]
        K+=w*(B.transpose(0,2,1)@D@B)*(r[:,None,None]*dr/2)
    A=diags([K[:,1,0],np.r_[K[:,0,0],0]+np.r_[0,K[:,1,1]],K[:,0,1]],[-1,0,1],format='csc')
    F=np.zeros(n+1);F[0]=ri*pi;F[-1]=-ro*po
    u=spsolve(A,F)
    assert np.max(abs(A@u-F))<2e-7
    return x,u
def run():
    cols='diametral_fit_um p_MPa fitted_bore_mm concentric_gap_um local_gap_um concentric_L_min slot_L_min eccentric_L_min max_local_Re abs_bore_hoop_MPa'
    rows=[]
    summary=[]
    for rev in 'ABC':
        per=[]
        for dim in product(*inputs(rev)):
            for hot in [0,1]:
                vals=evaluate(np.array(dim),hot)
                rows.append([rev,*dim,hot,*vals])
                per.append(vals)
        M=np.array(per)
        x=[rev,len(M),min(M[:,4]),max(M[:,7]),min(M[:,1]),max(M[:,1]),max(M[:,9]),max(M[:,8]),max(abs(M[:,5]/M[:,6]-1))*100]
        print(x)
        summary.append(x)
    write('corners.csv','rev bore_mm OD_mm seat_mm casing_mm rotor_mm length_mm warm '+cols,rows)
    write('comparison.csv','rev cases minimum_gap_um maximum_flow_L_min min_contact_MPa max_contact_MPa max_abs_hoop_MPa max_local_Re max_slot_diff_pct',summary)
    dim=nominal()
    a,b,d,c,s,L=dim/np.array([2,2,2,2,2,1])
    cold,warm=evaluate(dim,0),evaluate(dim,1)
    print('B midpoint dimensions',dim,'cold',cold,'warm',warm)
    results=[]
    for n in [4,8,16,32,64,128]:
        x,u=fem(a,b,0,1,E1,nu1,n)
        y,v=fem(d,c,1,0,E2,nu2,n)
        p=(b-d)/(v[0]-u[-1])
        g=(a+u[0]*p-s)*1000
        results.append([n,p,abs(p/cold[1]-1)*100,g,abs(g-cold[3])])
    print('FE check',results[-1])
    assert results[-1][2]<.001 and results[-1][4]<.001
    assert np.all(np.diff(np.array(results)[:,2])<0)
    write('mesh.csv','elements_per_body contact_MPa relative_diff_pct gap_um gap_diff_um',results)
    data=[]
    for label,ri,ro,pi,po,E,nu in [('ring',a,b,0,cold[1],E1,nu1),('hub',d,c,cold[1],0,E2,nu2)]:
        for r in np.linspace(ri,ro,201):
            u,sr,sh=cylinder(r,ri,ro,pi,po,E,nu)
            data.append([label,r,r+u,1000*u,sr,sh])
    write('stress.csv','part free_r_mm fitted_r_mm elastic_u_um radial_MPa hoop_MPa',data)
    # Hold the other B dimensions at their midpoints and vary only the fit.
    fit=[]
    for f in np.linspace(25,55,121):
        z=dim.copy()
        z[1]=50.0475+.5*(f-40)/1000
        z[2]=50.0075-.5*(f-40)/1000
        fit.append([f,*evaluate(z,0)])
    write('fit.csv','set_interference_um '+cols,fit)
    write('parts.csv','item part count material free_diameters_mm length_mm',
       [(1,'Stationary ring',1,'Bronze model','50.0475 OD / 40.0075 ID','30'),
        (2,'Housing coupon',1,'Steel model','80 OD / 50.0075 ID','30'),
        (3,'Rotor land',1,'Steel model','39.835 OD','60')])
if __name__=='__main__':run()
