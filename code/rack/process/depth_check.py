"""DC01 B. Bound the finished opening and branch flow from a groove depth reading.
All limits are deterministic. Run here with Python 3.12, NumPy and SciPy.
"""
import csv, sys
from itertools import product
from pathlib import Path
import numpy as np
from scipy.optimize import brentq
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
import design as geom
import window
E,J=3,7  # trial absolute bounds in micrometres, independent by passage
S,err,spread,f=612.,3.,1.,.02  # mL/min, mL/min, Pa, common viscosity fraction
wp,wm=4.03,3.97
assert geom.h==3 and geom.w==4 and geom.L==180 and len(geom.channels)==6
assert geom.mu==.00089 and window.E==err and (window.QMIN,window.PMAX)==(95.,60.)
def out(file,fields,rows):
    with (HERE/file).open('w',newline='') as stream:
        writer=csv.writer(stream);writer.writerow(fields.split())
        for row in rows:
            writer.writerow([float(x) if isinstance(x,(float,np.floating)) else x for x in row])

def response(t,D=spread):
    # t = half range of finished height in um. Evaluate two different adverse plates.
    lo,hi=geom.h-t/1000,geom.h+t/1000
    a=6e7*geom.C(wm,lo,179.90,n=801)/(1-f)
    b=6e7*geom.C(wp,hi,179.90,n=801)/(1-f)
    c=6e7*geom.C(wm,lo,180.10,n=801)/(1+f)
    qmin=a*((S-err)-5*b*D)/(a+5*b)
    pmax=(S+err)/(6*c)+5*D/6
    return qmin,pmax,a,b,c

def independent(t):
    # Build every section corner with the double sine series, independently of C.
    # Solve mass continuity from the pressure balance for each supply pattern.
    choices=list(product([wm,wp],[3-t/1000,3+t/1000]))
    patterns=np.asarray(list(product([0.,spread],repeat=6)))[:-1]
    dims=np.asarray(list(product(range(4),repeat=6)))
    mins,maxs,balance,difference,n=1e6,0.,0.,0.,0
    for L in [179.90,180.10]:
        g=np.array([window.sine(w,h,L,511) for w,h in choices])*6e7
        ref=np.array([geom.C(w,h,L,n=801) for w,h in choices])*6e7
        difference=max(difference,np.max(np.abs(g/ref-1)))
        for factor in [1-f,1+f]:
            conductance=g[dims]/factor
            for flow in [S-err,S+err]:
                head=(flow+conductance@patterns.T)/conductance.sum(axis=1,keepdims=True)
                q=(head[:,:,None]-patterns)*conductance[:,None,:]
                mins=min(mins,q.min());maxs=max(maxs,head.max())
                balance=max(balance,np.abs(q.sum(axis=2)-flow).max())
                n+=head.size
    q,p,*_=response(t)
    assert difference<8e-9 and balance<1e-9
    assert abs(q-mins)<1e-5 and abs(p-maxs)<1e-5 and n==2064384
    return (t,n,mins,maxs,abs(q-mins),abs(p-maxs),difference,balance)

def main():
    # At T=20 reproduce the previously published operating window using its original code.
    np.testing.assert_allclose(response(20)[:2],window.edges(S,spread,f),rtol=1e-9,atol=0.)
    readings=[]
    for r in range(0,26):
        t=r+E+J
        q,p,a,b,c=response(t)
        readings.append([r,E,J,t,3-t/1000,3+t/1000,q,p,int(t<=20),int(q>=95),int(p<=60),a,b,c])
    assert [max(row[0] for row in readings if row[i]) for i in [8,9,10]]==[10,12,14]
    out('readings.csv','reading_half_um error_um joining_um height_half_um min_mm max_mm min_flow_mL_min max_loss_Pa depth_ok flow_ok loss_ok a_mL_min_Pa b_mL_min_Pa c_mL_min_Pa',readings)
    rows=[]
    for e,j in product([0,2,3,5],[0,4,7,10,12,15,18,20]):
        budget=20-e-j
        rows.append([e,j,budget,'none' if budget<0 else 'nominal_only' if budget==0 else 'interval',
                     '' if budget<0 else 3-budget/1000,'' if budget<0 else 3+budget/1000])
    out('allowance.csv','error_um joining_um remaining_um outcome reading_min_mm reading_max_mm',rows)
    borders=[]
    for d in (0.,.5,1.,1.2,1.5,2.):
        # Root search on the unrounded hydraulic bounds, in micrometres.
        q=brentq(lambda t: response(t,d)[0]-95,0.,60.)
        p=brentq(lambda t: response(t,d)[1]-60,0.,60.)
        borders.append([d,20,q,p,min(20.,q,p)-E-J])
    out('thresholds.csv','spread_Pa drawing_limit_um flow_limit_um pressure_limit_um joint_reading_limit_um',borders)
    checks=[independent(t) for t in (10,20,21,23,25,30,35)]
    out('crosscheck.csv','height_half_um cases min_flow_mL_min max_loss_Pa flow_difference_mL_min loss_difference_Pa max_conductance_relative_error max_mass_residual_mL_min',checks)
    print('Balanced cases:',sum(r[1] for r in checks))
    print('Maximum errors in flow, loss, conductance (relative), flow balance:',np.max(np.array(checks)[:,4:],axis=0))
    print('Header spread, drawing, flow, pressure and combined reading limits',borders[2])
if __name__=='__main__':main()
