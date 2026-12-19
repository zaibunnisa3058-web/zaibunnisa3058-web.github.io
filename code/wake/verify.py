"""Run under Python 3 with NumPy. Pass --run to compile the solver and create all datasets."""
import csv, sys, subprocess
from pathlib import Path
import numpy as np
base = Path(__file__).resolve().parent
out = Path.cwd()
cases = [('10',10,.04),('20',20,.04),('30',30,.04),('20b',20,.025)]
reference = .30188  # FEATFLOW level 6, time subdivision 1/200

def periods(t,v):
    ix = np.where((t[:-1]>=6)&(v[:-1]<=0)&(v[1:]>0))[0]
    crossings = t[ix] - v[ix]*np.diff(t)[ix]/np.diff(v)[ix]
    assert len(crossings)>=16
    def st(z):
        return .1 / np.diff(z).mean()
    return len(ix)-1, st(crossings), st(crossings[crossings<=9]), st(crossings[crossings>=9])

def evaluate(folder,n,U):
    t,a,b,i,o = np.loadtxt(folder/'trace.csv',delimiter=',',skiprows=1).T
    np.testing.assert_allclose(t,np.arange(1,6001)*.002,atol=1e-11)
    x,y,s,rho,u,v = np.loadtxt(folder/'field.csv',delimiter=',',skiprows=1).T
    assert x.size==(22*n+1)*(41*n//10)
    assert np.isfinite([a,b,i,o]).all() and np.isfinite([rho,u,v]).all()
    assert abs(x.max()-2.2)<1e-8 and abs(y.max()+y.min()-.41)<1e-8
    assert np.all(s==(((x-.2)**2+(y-.2)**2)<=.05**2))
    assert rho.min()>.95 and rho.max()<1.05
    iy=x==0
    np.testing.assert_allclose(u[iy],6*(y[iy]/.41)*(1-y[iy]/.41),atol=1e-8)
    np.testing.assert_allclose(v[iy],0,atol=1e-9)
    np.testing.assert_allclose(rho[x==x.max()],1)
    for px,ts in [(.5,a),(.8,b)]:
        p=x==px
        np.testing.assert_allclose(ts[-1],np.interp(.2,y[p],v[p]),atol=1e-7)
    k,st,early,late=periods(t,a)
    _,stb,_,_=periods(t,b)
    mach=U*np.sqrt(3)*np.hypot(u,v).max()
    ii,oo=i[t>=6].mean(),o[t>=6].mean()
    imbalance=100*abs(ii-oo)/ii
    assert abs(st/stb-1)<.01 and abs(early/late-1)<.01
    assert mach<.2 and imbalance<1
    return [folder.name,n,22*n+1,41*n//10,.1/n,.1/n*U,U,k,st*10,st,stb,early,late,
            100*(st/reference-1),ii,oo,imbalance,mach]

def main():
    if '--run' in sys.argv:
        subprocess.run(['g++','-std=c++17','-O3',str(base/'wake.cpp'),'-o',str(out/'wake_solver')],check=True)
        for name,n,U in cases:
            (out/name).mkdir(exist_ok=True)
            subprocess.run([str(out/'wake_solver'),str(n),str(U),'12'],cwd=out/name,check=True)
    rows=[evaluate(out/name,n,U) for name,n,U in cases]
    assert abs(rows[2][9]/reference-1)<.01
    assert abs(rows[2][9]/rows[1][9]-1)<.02 and abs(rows[3][9]/rows[1][9]-1)<.02
    with open(out/'summary.csv','w',newline='') as f:
        w=csv.writer(f)
        w.writerow('run,N_per_D,nx,ny,dx_m,dt_s,lattice_speed,periods_A,f_Hz,St_A,St_B,St_A_6_to_9s,St_A_9_to_12s,delta_reference_pct,mean_in_kg_s_m,mean_out_kg_s_m,imbalance_pct,final_max_Mach'.split(','))
        w.writerows(rows)
    print('Checks passed. Finest Strouhal number:',rows[2][9])
if __name__=='__main__': main()
