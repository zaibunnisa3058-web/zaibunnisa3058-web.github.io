"""TI01. Steady 3D finite volumes in the lid, 1D local pad resistance.
Geometry inputs and dimensions in mm. Solver in SI. Temperatures in deg C.
"""
from itertools import product
import csv,zipfile
import numpy as np
from scipy.fft import dctn,idctn
from scipy.sparse import diags, kronsum
from scipy.sparse.linalg import cg

K=167.0          # lid conductivity, W/(m K)
KP=4.0           # assumed installed pad conductivity, W/(m K)
P=60.0           # heat entering lid, W
REF=30.0         # bulk coolant, deg C
H=2500.0         # effective convection coefficient, W/(m2 K)
A=.036**2        # loaded area, m2
RC=4.e-5         # both contacts together, m2 K/W
def save(name,head,rows):
    with open(name+'.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow(head.split());w.writerows(rows)
def lap(n):
    m=np.arange(n)
    return 4*np.sin(np.pi*m/(2*n))**2
def solve(n=2,h=H,uniform=False,depth=6.):
    """n cells/mm in plane. DCT diagonalization and exact layer elimination.
    Area conductances in W/(m2 K). Array order is y,x in every layer.
    """
    nx,ny,nz=100*n,64*n,6*n
    dx=.001/n; dz=depth*.001/nz
    x=(np.arange(nx)+.5)/n
    y=(np.arange(ny)+.5)/n
    heat=np.full((ny,nx),P/.0064) if uniform else ((np.abs(x-50)<18)&(np.abs(y[:,None]-32)<18))*P/A
    np.testing.assert_allclose(heat.sum()*dx**2,P)
    q=dctn(heat,type=2,norm='ortho')
    inplane=K*dz*(lap(nx)[None,:]+lap(ny)[:,None])/dx**2
    contact=1/(.5*dz/K+1/h)
    normal=K/dz
    # Start at the cooled face and collapse the remaining series path per mode.
    Y=inplane+contact
    ratio=np.ones_like(Y)
    for _ in range(nz-1):
        ratio*=normal/(normal+Y)
        Y=inplane+normal*Y/(normal+Y)
    hot=idctn(q/Y,type=2,norm='ortho')+heat*.5*dz/K+REF
    cold=REF+idctn(q*ratio/Y,type=2,norm='ortho')*contact/h
    removed=(cold-REF).sum()*h*dx**2
    np.testing.assert_allclose(removed,P,rtol=1.e-10)
    assert np.allclose(hot,hot[::-1,::-1]) and cold.min()>REF
    return x,y,hot,cold,removed
def direct():
    """Independent 1 mm grid, using a sparse operator in physical space."""
    def one(N):
        d=np.ones(N)*2;d[0]=d[-1]=1
        return diags([-np.ones(N-1),d,-np.ones(N-1)],[-1,0,1])
    dx=.001
    B=kronsum(kronsum(one(100),one(64)),one(6)).tocsr()*(dx*K)
    top=np.zeros((6,64,100));top[-1]=dx**2/(1/H+.5*dx/K)
    B=B+diags(top.ravel())
    F=np.zeros_like(top);F[0,14:50,32:68]=P*dx**2/A
    import threadpoolctl
    with threadpoolctl.threadpool_limits(limits=1):
        t,info=cg(B,F.ravel(),rtol=1e-12,atol=0,maxiter=2000)
    assert info==0
    T=t.reshape(top.shape)[0]+F[0]/(2*dx*K)+REF
    e=np.max(abs(solve(1)[2]-T))
    assert e<1.e-8
    return e
def heater(peak,gap,rc=RC,kp=KP):
    return peak+P/A*(gap*.001/kp+rc)
def run():
    lid=solve(2,uniform=True)
    flat=REF+P/.0064*(1/H+.006/K)
    np.testing.assert_allclose(lid[2],flat,rtol=1.e-11)
    print('Uniform solution',flat,'max error',abs(lid[2]-flat).max())
    print('Independent 38400 cell max difference K',direct())
    m=[]
    for n in (1,2,4,8):
        x,y,l,c,out=solve(n)
        m.append([1/n,len(x)*len(y)*6*n,l.max(),c.max(),heater(l.max(),.8),out,abs(out-P)])
    save('mesh','pitch_mm cells hot_lid_C cold_lid_C heater_C removed_W balance_W',m)
    print('Meshes',m)
    assert abs(m[-1][2]-m[-2][2])<.002
    vals=[]
    for t in [5.95,6.,6.05]:
        peak=solve(4,depth=t)[2].max()
        vals.append([t,peak,heater(peak,.86),heater(peak,.86,1.e-4)])
    save('lid','depth_mm peak_C max_gap_C higher_contact_C',vals)
    print('Lid effects',vals)
    rows=[]
    for rev,tol in [('A',.06),('B',.02)]:
        for a,b,c,d in product([-1,1],repeat=4):
            stop=6.8+a*tol
            chip=6.+b*.025
            drift=c*.015
            pad=1+d*.04
            g=stop-chip+drift
            comp=100*(1-g/pad)
            rows.append([rev,stop,chip,drift,pad,g,comp,'pass' if 10<=comp<=30 else 'reject',heater(m[2][2],g)])
        data=[i for i in rows if i[0]==rev]
        print(rev,'compression',min(r[6] for r in data),max(r[6] for r in data),'rejects',sum(r[7]=='reject' for r in data))
    save('corners','version stop_mm heater_mm seating_mm pad_mm gap_mm compression_pct result heater_C',rows)
    # Displayed fields use the 0.25 mm mesh. One temperature per cell face.
    x,y,l,c,out=solve(4)
    print('Map ranges',l.min(),l.max(),c.min(),c.max())
    X,Y=np.meshgrid(x,y)
    with open('faces.dat','w') as f:
        f.write('TITLE="TI01 lid face results"\nVARIABLES="X_mm" "Y_mm" "Hot_C" "Cooled_C"\nZONE T="60 W", I=400,J=256,DATAPACKING=POINT\n')
        np.savetxt(f,np.column_stack([v.ravel() for v in [X,Y,l,c]]),fmt='%.9g')
    with zipfile.ZipFile('faces.zip','w',compression=zipfile.ZIP_DEFLATED) as z:z.write('faces.dat')
    save('profile','x_mm y_mm hot_lid_C cold_lid_C',zip(x,np.full_like(x,y[128]),l[128],c[128]))
    caution=[]
    for u in (1000,1500,2000,2500,3000,4000):
        peak=solve(4,h=u)[2].max()
        caution.append([u,peak,heater(peak,.86),heater(peak,.86,1.e-4)])
    save('cooling','h_W_m2K max_lid_C at_086_C at_086_higher_contact_C',caution)
    print('Lid resistance',(l.max()-REF)/P,'nominal heater',heater(l.max(),.80),'at .86',heater(l.max(),.86),'worst contact',heater(l.max(),.86,.0001))
    sweep=[]
    for g in np.linspace(.68,.92,121):
        temp=heater(l.max(),g)
        sweep.append([g,100*(1-g/.96),100*(1-g/1.04),temp,heater(l.max(),g,1e-4),P*(55-REF)/(temp-REF)])
    save('sweep','gap_mm min_compression_pct max_compression_pct heater_C higher_contact_C power55_W',sweep)
    print('Allowable R contacts at 55 C and .86 mm', (55-l.max())*A/P-.00086/KP)
    for nodes in (1,2,4):
        peak=solve(nodes)[2].max()
        assert abs(peak-m[-1][2])<.03
if __name__=='__main__':run()
