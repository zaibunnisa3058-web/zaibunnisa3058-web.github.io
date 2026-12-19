"""DC01. Machined coolant plate. Lengths in mm unless SI units are marked."""
from itertools import product
from pathlib import Path
import csv
import numpy as np
L,W,B,T=180.,100.,9.,3.
X=np.array([12.,64.,116.,168.])
Y=np.array([5.,95.])
channels=np.arange(15.,86.,14.)
holes=[(x,y) for y in Y for x in X]
w,h=4.,3.
diameter=5.
mu,rho,cp=.00089,997.,4180.
Q=.60/60000 # total, m3/s
P=120.
def write(name,names,data):
    with open(name,'w',newline='') as stream:
        c=csv.writer(stream)
        c.writerow(names.split())
        c.writerows(data)
def C(width,depth,length=L,n=199):
    """Volume conductance (m^3/s)/Pa. The depth is the shorter side."""
    a,b=np.array([depth,width])*1e-3
    assert 0<a<=b
    k=np.arange(1,n+1,2,dtype=float)
    return b*a**3*(1-192*a/(np.pi**5*b)*np.sum(np.tanh(k*np.pi*b/(2*a))/k**5))/(12*mu*length*.001)
def hydraulic(tw,th,bias=0.,length=L):
    lo,hi=C(w-tw,h-th,length),C(w+tw,h+th,length)
    # One branch sees a pressure deficit relative to the five healthy branches.
    p=(Q+lo*bias)/(lo+5*hi)
    f=lo*(p-bias)
    g=hi*p
    assert 0<f<=g+1e-14 and abs(f+5*g-Q)<1.e-16
    return f*60000,g*60000,p,Q/(6*lo),100*f/(Q/6),(P/6)/(f*rho*cp)
def run():
    assert len(channels)==6 and len(holes)==8
    headings='revision width_half_mm depth_half_mm weak_L_min healthy_L_min mixed_Pa all_small_Pa share_pct weak_rise_K'
    results=[]
    for name,tw,th in [('nominal',0.,0.),('A',.05,.05),('B',.03,.02)]:
        z=hydraulic(tw,th)
        results.append([name,tw,th,*z])
        print(name,z)
        # Enumerate all 4^6 independent channel size corners with one common length.
        sizes=np.array([C(w+i*tw,h+j*th) for i,j in product((-1,1),repeat=2)])
        corners=sizes[np.array(list(product(range(4),repeat=6)))]
        flows=Q*corners/corners.sum(axis=1)[:,None]
        np.testing.assert_allclose(flows.sum(axis=1),Q,atol=1.e-15)
        np.testing.assert_allclose([flows.min()*60000,max(Q/corners.sum(axis=1))],[z[0],z[3]],rtol=1e-11)
        np.testing.assert_allclose(C(w-tw,h-th),C(w-tw,h-th,n=801),rtol=1e-9,atol=1e-18)
    write('comparison.csv',headings,results)
    sweep=[[i,j,*hydraulic(i/1000,j/1000)] for i in range(0,61) for j in range(0,61)]
    write('tradeoff.csv','width_half_um depth_half_um '+headings.split('depth_half_mm ')[1],sweep)
    print('largest depth half tolerance at width +/-30 um',max(row[1] for row in sweep if row[0]==30 and row[-2]>=95))
    bias=np.linspace(0,3,121)
    write('header.csv','deficit_Pa weak_L_min healthy_L_min available_Pa all_small_uniform_Pa share_pct rise_K',[[i,*hydraulic(.03,.020,i)] for i in bias])
    threshold=1.01*Q/(6*C(4.03,3.02))-.95*Q/(6*C(3.97,2.98))
    print('95 pct threshold Pa',threshold,'at 1 Pa',hydraulic(.03,.02,1.)[4])
    print('upper pressure',hydraulic(.03,.02,0.,180.1)[3])
    print('ligament, minimum base, assembly clearance, edge stock',
          14-2*.05-4.03,(B-.04)-3.02, (5-4.52)/2-.16/2-.14/2,99.9-95-.08-5.1/2)
    # Constructed inspection exercise. Entries describe straight axes parallel to the datum normal.
    offsets=[(.012,-.019),(-.024,.030),(.050,.042),(-.067,.020),(.023,.010),(.060,-.060),(-.023,-.035),(.051,.056)]
    records=[]
    for j,((x,y),(dx,dy)) in enumerate(zip(holes,offsets)):
        D=[5.01,5.04,5.03,5.07,5.08,5.05,5.02,5.06][j]
        error=2*np.hypot(dx,dy)
        records.append([j+1,x,y,x+dx,y+dy,D,error,'pass' if 5<=D<=5.1 and error<=.16 else 'reject'])
    assert [r[0] for r in records if r[-1]=='reject']==[6]
    write('inspection.csv','hole basic_x_mm basic_y_mm simulated_x_mm simulated_y_mm size_mm position_diameter_mm result',records)
    write('parts.csv','item part count stock finished_envelope_mm process',
      [(1,'DC01 base',1,'aluminium plate','180 x 100 x 9','Mill grooves before bonding'),
       (2,'DC01 lid',1,'aluminium sheet','180 x 100 x 3','Bond, finish datums and through drill as a pair')])
    # Per lane balanced enthalpy model at independent worst dimensional corners.
    s=np.linspace(0,180,181)
    data=[]
    for a in results:
        weak,other=a[3:5]
        flows=np.array([other]*3+[weak]+[other]*2)/60000
        rise=(P/6)/(rho*cp*flows)
        np.testing.assert_allclose(np.dot(flows,rise)*rho*cp,P)
        for x in s:data.append([a[0],x,*list(25+rise*x/180)])
    write('stations.csv','revision x_mm '+ ' '.join('bulk_'+str(k)+'_C' for k in range(1,7)),data)
if __name__=='__main__':run()
