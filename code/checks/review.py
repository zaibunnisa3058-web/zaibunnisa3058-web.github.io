"""Rebuild the 15 engineering checks from the original study files. Run with Python 3 and NumPy."""
from pathlib import Path
import csv, math
from importlib.util import spec_from_file_location, module_from_spec
import numpy as np
HERE=Path(__file__).resolve().parent
C=HERE.parent
def rows(key):
    with (C/(key+'.csv')).open() as stream:return list(csv.DictReader(stream))
def read(key):
    return np.loadtxt(C/(key+'.csv'),delimiter=',',skiprows=1,ndmin=2)
def store(k,header,data):
    with (HERE/(k+'.csv')).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header.split(','))
        for row in data:
            w.writerow([f'{v:.12g}' if isinstance(v,(float,np.floating)) else v for v in row])
def same(a,b):np.testing.assert_allclose(a,b,rtol=1e-8,atol=1e-10)
# Smallest branch at the lower width and height limits, five others at their upper limits.
spec=spec_from_file_location('plate',C/'rack'/'design.py')
plate=module_from_spec(spec)
spec.loader.exec_module(plate)
out=[]
for t in range(31):
    f0=1000*plate.hydraulic(.03,t/1000,0)[0]
    f1=1000*plate.hydraulic(.03,t/1000,1)[0]
    p=(f0-95)/(f0-f1)
    same(1000*plate.hydraulic(.03,t/1000,p)[0],95)
    out.append((t,f0,f1,p))
same(out[20][1],1000*read('rack/header')[0,1])
store('rack','depth_half_width_um,equal_supply_mL_min,deficit_1Pa_mL_min,signed_deficit_at_95_Pa',out)
# Rebalance the same channel array at fixed pressure instead of fixed total flow.
q=read('cooling_results')
fixed=q[:,1:7]*q[0,-1]/q[:,7,None]
same(fixed[:,[0,1,2,4,5]],np.full((101,5),.5/6))
same(q[:,1:7].sum(1),.5)
store('plate','height_loss_um,controlled_flow_mL_min,required_Pa,constant_head_mL_min,constant_head_total_mL_min',zip(q[:,0],1e3*q[:,4],q[:,7],1e3*fixed[:,3],1e3*fixed.sum(1)))
# Heat carried by the water, in SI units. Pressure losses cover straight channels only.
E=read('energy')
Q=120/(997*4180*2)*60000
rates=np.sort(np.r_[E[:,0],Q])
pressure=E[0,1]*rates/E[0,0]
rise=120*60000/(997*4180*rates)
same(rise[rates!=Q],E[:,3])
same(pressure[rates!=Q],E[:,1])
store('energy','flow_L_min,water_rise_K,straights_Pa,straights_mW',zip(rates,rise,pressure,pressure*rates/60))
# Local thermal differences at matched stations versus the peak difference.
t=read('cp01/stations')
imax=np.argmax(t[:,3])
assert t[imax,0]==95.75
store('thermal','base_station_mm,full_C,strip_C,local_strip_minus_full_K,strip_peak_minus_station_K',zip(t[:,0],t[:,2],t[:,3],t[:,3]-t[:,2],t[imax,3]-t[:,3]))
# Each of the six held out fields has the same number of surface samples.
a=read('cp01/thermal_pod')
out=[]
for r in [0,-1,1,2,3,4]:
    X=a[a[:,0]==r]
    assert len(X)==6
    same(X[:,3]-X[:,2],X[:,4])
    e=1000*abs(X[:,4])
    out.append((r,max(e),np.median(e),np.mean(e),max(1000*X[:,5]),np.sqrt(np.mean((1000*X[:,6])**2))))
store('heatpod','mode_count_0linear_neg1cubic,worst_peak_mK,median_peak_mK,mean_abs_peak_mK,max_pointwise_mK,pooled_rmse_mK',out)
# Contact resistance budget for a 36 mm square heater.
qflux=60/.036**2
t=read('interface/cooling')
limits=(55-t[:,1])/qflux-.00086/4
same(t[:,1]+qflux*(.00086/4+.00004),t[:,2])
same(t[:,1]+qflux*(.00086/4+.0001),t[:,3])
store('interface','h_W_m2K,limit_m2K_W,margin_reference_K,margin_high_resistance_K',zip(t[:,0],limits,55-t[:,2],55-t[:,3]))
# Find the limiting assembly separately for leakage and clearance.
b=[r for r in rows('ring/corners') if r['rev']=='B']
assert len(b)==128
gap=np.array([float(x['concentric_gap_um']) for x in b])
slot=np.array([float(x['slot_L_min']) for x in b])
def leakage(e):return slot*(1+1.5*(e/gap)**2)
same(leakage(20),[float(x['eccentric_L_min']) for x in b])
e1=min(gap)-30
e2=min(gap*np.sqrt((.35/slot-1)/1.5))
assert e1<e2<min(gap)
same(max(leakage(e2)),.35)
store('ring','offset_um,least_gap_um,max_bypass_L_min',[(e,min(gap)-e,max(leakage(e))) for e in (0,10,20,e1,e2,25,30)])
# Equal point loads, N and mm. Share of the total assembly load varies.
I=(40*80**3-32*72**3)/12
out=[]
for s in [.5,.55,.6,.65,.7,.75]:
    P=2000*s/2
    d=P*300*(3*1200**2-4*300**2)/(24*200000*I)
    out.append((s,P,2000*(1-s),P*.3,P*300*40/I,d))
same(read('rail')[:,2],np.full(5,out[0][-1]))
store('skid','fraction_on_studied_rail,point_load_N,other_rail_total_N,bending_Nm,fibre_stress_MPa,midspan_mm',out)
a=read('arm')
beam=400*140**3/(3*200000*(50*8**3/12))
# First order rigid support rotation. Arm bending is unchanged.
store('bracket','assumed_mount_angle_deg,support_motion_mm,fine_plus_support_mm,beam_plus_support_mm',
      [(d,z,z+a[-1,3],z+beam) for d in [0,.01,.025,.05,.1] for z in [140*math.radians(d)]])
# Independent crossing times by linear interpolation.
t=read('wake/trace')
times=t[:,0]
out=[]
for n,x in [(1,.5),(2,.8)]:
    y=t[:,n]
    j=np.where((times[:-1]>=6)&(y[:-1]<=0)&(y[1:]>0))[0]
    u=times[j]-y[j]*np.diff(times)[j]/np.diff(y)[j]
    for lo,hi in [(6,12),(6,9),(9,12)]:
        v=u[(u>=lo)&(u<=hi)]
        c=np.diff(v)
        out.append([x,len(c),v[0],v[-1],min(c),max(c),c.mean(),1/c.mean()])
z=rows('wake/summary')[2]
same(out[0][-1],float(z['f_Hz']))
same(out[3][-1],10*float(z['St_B']))
store('wake','probe_m,intervals,first_crossing_s,last_crossing_s,shortest_s,longest_s,mean_s,frequency_Hz',out)
# Observation groups at Re = 41. Each length uses the same diameter.
L=read('start/lengths')
assert len(L)==9
out=[]
for k in [6,7,8,9,11]:
    e=L[:,k]-L[:,1]
    out.append([list(rows('start/lengths')[0])[k],np.sqrt(np.mean(e**2)),np.sqrt(np.mean(e[:6]**2)),np.sqrt(np.mean(e[6:]**2)),100*(e[6:]@e[6:])/(e@e),np.mean(e),e[-1]])
store('start','run,all_rms_D,first_six_rms_D,last_three_rms_D,late_squared_share_pct,bias_D,final_error_D',out)
# Two components at each fluid point. Store the mean once.
s=read('wake/modes')[:,1]
m=2*36571
nt=len(s)
assert nt==36
out=[]
for k in range(1,nt+1):
    residual=np.linalg.norm(s[k:])/np.linalg.norm(s)
    out.append((k,100*(1-residual**2),residual*100,m+k*m+k*nt,100*(m+k*m+k*nt)/(m*nt)))
same(np.array(out)[:12,2]/100,read('wake/modes')[:12,4])
store('pod','modes,squared_share_pct,field_residual_pct,stored_values,percent_of_uncentred_data',out)
# Mean of frame ratios for each second. This differs from a norm of the full matrix.
A=read('rom/trace_test')
out=[]
for j in range(4):
    Z=A[60*j:60*(j+1)]
    out.append([j+1,np.mean(Z[:,4])*100,np.mean(Z[:,6])*100,np.max(Z[:,4])*100,np.max(Z[:,6])*100,int(np.sum(Z[:,4]<Z[:,6]))])
store('rom','second,forecast_mean_frame_pct,replay_mean_frame_pct,forecast_peak_frame_pct,replay_peak_frame_pct,forecast_closer_count',out)
v=read('rom/noise')
c=(v[1:,1]**2-v[0,1]**2)/v[1:,0]**2
same(c,np.repeat(c.mean(),len(c)))
sigma=math.sqrt((.1**2-v[0,1]**2)/c.mean())
store('sensors','noise_sd_m_s,predicted_error_pct,noise_only_rms_pct',[(x,100*math.sqrt(v[0,1]**2+c.mean()*x*x),100*x*math.sqrt(c.mean())) for x in sorted([*v[:,0],sigma])])
f=read('rom/spectrum')
df=f[1,0]-f[0,0]
total=f[:,1].sum()*df
same(f[:,2:].sum(1),f[:,1])
store('spod','Hz,one_bin_m2_s2,one_bin_pct,three_bin_m2_s2,three_bin_pct,first_mode_in_bin_pct',
      [(f[i,0],f[i,1]*df,100*f[i,1]*df/total,v,100*v/total,100*f[i,2]/f[i,1]) for i in (6,12,18) for v in (f[i-1:i+2,1].sum()*df,)])
print('All 15 engineering checks completed.')
