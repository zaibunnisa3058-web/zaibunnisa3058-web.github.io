"""DC01 revision B. Bound a commanded total flow using the two passage criteria.
Run from code/rack. All dimensions passed to design.C are in mm. Flow outputs
are mL/min. D bounds the spread in driving pressure, not the pump head.
"""
import csv
from itertools import product
import numpy as np
import design as base

GAIN = 6.e7  # m3/s to mL/min
QMIN, PMAX, E = 95., 60., 3.
LS, LL = base.L - .10, base.L + .10
SIZES = list(product((base.w-.03, base.w+.03), (base.h-.02, base.h+.02)))
a, b = [GAIN * base.C(w, h, LS) for w, h in (SIZES[0], SIZES[3])]
c = GAIN * base.C(*SIZES[0], LL)

def band(D, f=0., error=E):
    """All six share one viscosity in [(1-f)mu,(1+f)mu] and a common length."""
    if D < 0 or not 0 <= f < 1 or error < 0:
        raise ValueError('Negative bounds or nonpositive viscosity')
    return (QMIN*(1+5*b/a) + 5*b*D/(1-f) + error,
            6*c*(PMAX-5*D/6)/(1+f) - error)

def edges(S, D, f=0., error=E):
    """Different limiting configurations for flow and pressure, respectively."""
    return (a*(S-error-5*b*D/(1-f))/(a+5*b),
            (S+error)*(1+f)/(6*c)+5*D/6)

def crossing(f=0., error=E):
    lo, hi = band(0., f, error)
    return (hi-lo)/(5*b/(1-f)+5*c/(1+f))

def sine(w, h, L, n):
    """Project the constant forcing onto the no slip rectangle eigenfunctions.
    Integral of sin(m pi x/w) is 2w/(m pi) for odd m and zero for even m.
    Multiply by the corresponding integrals in y to obtain volume flow.
    """
    w, h, L = np.array([w,h,L])*1.e-3
    m = np.arange(1,n+1,2,dtype=float)[:,None]
    k = m.T
    return 64*w*h/(base.mu*np.pi**6*L)*np.sum(1/((m*k)**2*((m/w)**2+(k/h)**2)))

def convergence():
    rows = []
    for method, ns in [('sine', (15,31,63,127,255,511)), ('tanh',(15,31,63,127,199))]:
        for n in ns:
            errors = []
            for w,h in SIZES:
                for L in (LS,LL):
                    ref = base.C(w,h,L,801)
                    v = (sine if method=='sine' else base.C)(w,h,L,n)
                    errors.append(abs(v/ref-1))
            rows.append([method,n,max(errors)])
        assert max(errors) < (1.e-8 if method=='sine' else 1.e-9)
    base.write('series.csv','method highest_odd_index max_relative_error_vs_tanh_801',rows)
    print('Max relative series errors',rows[5],rows[-1])

def enumerate_bounds():
    # Check both ends of every pressure interval and width/depth box.
    # One channel must have zero deficit by definition. D is a bound.
    patterns = np.array(list(product((0.,1.),repeat=6)))[:-1]
    dims = np.array(list(product(range(4),repeat=6)))
    tests = [(600,0.,0.),(600,1.,0.),(615,1.,0.),(615,2.,0.),
             (615,1.,.02),(612,1.,.02),(612,1.,.03)]
    rows = []
    for S,D,f in tests:
        qfloor, pceil = edges(S,D,f)
        smallest, largest = np.inf, 0.
        for L in (LS,LL):
            for factor in sorted({1-f,1+f}):
                g = GAIN*np.array([base.C(w,h,L,801) for w,h in SIZES])[dims]/factor
                deficits = D*patterns if D else patterns[:1]
                for Qt in (S-E, S+E):
                    p = (Qt+g@deficits.T)/g.sum(axis=1,keepdims=True)
                    dp = p[:,:,None]-deficits[None,:,:]
                    q = g[:,None,:]*dp
                    assert np.all(q>0.)
                    balance = abs(q.sum(axis=2)-Qt).max()
                    rise = (base.P/6)/(base.rho*base.cp*q/GAIN)
                    power = (q/GAIN * rise).sum(axis=2)*base.rho*base.cp
                    heat = abs(power-base.P).max()
                    assert balance < 2.e-10 and heat < 1.e-10
                    smallest = min(q.min(),smallest)
                    largest = max(dp.max(),largest)
                    rows.append([S,D,f,L,factor,Qt,p.size,q.min(),dp.max(),balance,heat])
        np.testing.assert_allclose([qfloor,pceil],[smallest,largest],rtol=1e-9,atol=0.)
    base.write('corners.csv','command_mL_min D_Pa mu_bound_fraction L_mm mu_ratio actual_mL_min cases min_q_mL_min max_dp_Pa max_abs_balance_mL_min max_abs_heat_W',rows)
    print('Configurations including flow and property endpoints',sum(r[6] for r in rows))
    print('Max residuals (mL/min, W)',np.max(np.array(rows)[:,9:],axis=0))

def evaluate():
    rows = []
    for f in [0.,.01,.02,.03,.05]:
        for j in range(121):
            D = j/40
            lo,hi = band(D,f)
            q,p = edges(615,D,f)
            q2,p2 = edges(612,D,f)
            q0,p0 = edges(600,D,f)
            assert abs(edges(lo,D,f)[0]-QMIN)<1.e-10
            assert abs(edges(hi,D,f)[1]-PMAX)<1.e-10
            for S in (600,612,615):
                qr,pr = edges(S,D,f)
                assert (lo<=S<=hi) == (qr>=QMIN and pr<=PMAX)
            rows.append([D,f,E,lo,hi,int(lo<=hi),q0,p0,q,p,q2,p2])
    base.write('window.csv','D_Pa mu_bound_fraction error_mL_min lower_mL_min upper_mL_min feasible min_q600_mL_min max_dp600_Pa min_q615_mL_min max_dp615_Pa min_q612_mL_min max_dp612_Pa',rows)
    # At nominal length, exact control and one deficit the original sweep must agree.
    with open('header.csv',newline='') as stream:
        data=list(csv.DictReader(stream))
    assert len(data)==121
    for row in data:
        D=float(row['deficit_Pa'])
        np.testing.assert_allclose(edges(600,D*LS/base.L,0.,0.)[0],
                                   1000*float(row['weak_L_min']),rtol=1.e-12,atol=0.)
    print('Conductances a,b,c (mL/min/Pa)',a,b,c)
    for D,f in [(0,0),(1,0),(1.5,0),(2,0),(1,.02),(1,.03)]:
        print('D, viscosity bound, band, extrema at 615 and 612',D,f,band(D,f),edges(615,D,f),edges(612,D,f))
    print('Last feasible spread (Pa)',crossing(),crossing(.02))
    print('Weak bulk rise (K), 612 at 2 percent',base.P/6/(base.rho*base.cp*edges(612,1,.02)[0]/GAIN))

def decision():
    # Repeat the original tolerance check with only this package.
    allocation = []
    for n in range(31):
        x,y = [1000*base.hydraulic(.03,n/1000,d)[0] for d in (0.,1.)]
        limit=(x-QMIN)/(x-y)
        assert abs(1000*base.hydraulic(.03,n/1000,limit)[0]-QMIN)<1.e-9
        allocation.append([n,x,y,limit])
    assert max(item[0] for item in allocation if item[2]>=QMIN)==10
    base.write('depth.csv','depth_half_width_um equal_supply_mL_min deficit_1Pa_mL_min signed_deficit_at_95_Pa',allocation)

    # One candidate only. A conservative Reynolds bound combines the maximum
    # allowed pressure, maximum conductance and minimum sum of side lengths.
    S,D,f = 612.,1.,.02
    q,p = edges(S,D,f)
    assert q>=QMIN and p<=PMAX
    vmax = b*PMAX/(GAIN*(1-f))  # m3/s
    re = 2*base.rho*vmax/(base.mu*(1-f)*sum(SIZES[0])*1.e-3)
    g,dz = 9.81, .05  # m/s2 and mm, proposed metrology check
    offset = base.rho*g*dz*1.e-3
    base.write('trial.csv','command_mL_min D_Pa mu_bound_fraction q_margin_mL_min dp_margin_Pa g_m_s2 dz_mm offset_Pa equivalent_height_mm Re_bound',
               [[S,D,f,q-QMIN,PMAX-p,g,dz,offset,1.e3*(PMAX-p)/(base.rho*g),re]])
    assert offset>PMAX-p and re<650
    print('Uncorrected elevation effect (Pa), Re upper bound',offset,re)

if __name__=='__main__':
    convergence()
    enumerate_bounds()
    evaluate()
    decision()
