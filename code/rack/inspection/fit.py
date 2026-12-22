"""DC01 B. Compare the drawing position limit and a straight stud fit.
Inputs from the parent rack folder. Calculations in micrometres except where labelled.
Run Python 3.12 with assertions enabled.
"""
import csv,math
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parent
def rows(p):
    with open(p,newline='') as stream:return list(csv.DictReader(stream))
def write(file,fields,data):
    with (root/file).open('w',newline='') as out:
        writer=csv.writer(out)
        writer.writerow(fields.split())
        writer.writerows([[round(v,9) if isinstance(v,float) else v for v in row] for row in data])
HOLE_MIN,HOLE_MAX=5000,5100
STUD,STUD_ZONE,HOLE_ZONE=4520,140,160
def status(e,u):
    # u bounds the radial error of the centre vector, not the error of each coordinate.
    if e+2*u<=HOLE_ZONE:return 'Pass'
    if e-2*u>HOLE_ZONE:return 'Reject'
    return 'Recheck'
def run():
    source=rows(root.parent/'inspection.csv')
    assert len(source)==8
    results=[]
    for i,r in enumerate(source):
        n=int(r['hole'])
        x,y=[float(r['basic_'+c+'_mm']) for c in 'xy']
        assert n==i+1 and x==[12,64,116,168][i%4] and y==[5,95][i//4]
        dx,dy=[round(1000*(float(r['simulated_'+c+'_mm'])-k),8) for c,k in zip('xy',[x,y])]
        D=1000*float(r['size_mm'])
        assert HOLE_MIN<=D<=HOLE_MAX
        radius=math.hypot(dx,dy)
        e=2*radius
        assert abs(e-1000*float(r['position_diameter_mm']))<1.e-8
        assert status(e,0).lower()==r['result']
        # Lower clearance bound at zero frame shift, consuming the full stud allowance.
        g=(D-STUD-STUD_ZONE-e)/2
        results.append([n,x,y,D,dx,dy,e,g,*[status(e,u) for u in (0,2,5)]])
    assert [r[0] for r in results if r[-3]=='Reject']==[6]
    assert [r[0] for r in results if r[-1]=='Recheck']==[6,8]
    write('axes.csv','hole X_mm Y_mm size_um dx_um dy_um error_diameter_um clearance_0_um exact u2_um u5_um',results)
    # Lower bound on the minimum clearance of the complete pattern.
    # Only the limiting pair needs to attain its bound for the pattern minimum to attain it.
    target=min(results,key=lambda row:row[7])
    assert target[0]==6
    g0=(HOLE_MIN-STUD-HOLE_ZONE-STUD_ZONE)/2
    g6=target[7]
    assert abs(g0-90)<1.e-10
    # Cross check with 2D centres and a single common translation vector.
    offsets=np.array([r[4:6] for r in results])
    radii=np.array([r[3]/2 for r in results])
    studs=-(STUD_ZONE/2)*offsets/np.linalg.norm(offsets,axis=1)[:,None]
    unit=offsets[5]/np.linalg.norm(offsets[5])
    sweep=[]
    for d in range(121):
        gap=radii-STUD/2-np.linalg.norm(offsets-studs+d*unit,axis=1)
        assert abs(min(gap)-(g6-d))<1.e-9 and gap.argmin()==5
        design_gap=HOLE_MIN/2-STUD/2-math.dist((HOLE_ZONE/2,0),(-STUD_ZONE/2-d,0))
        assert abs(design_gap-(g0-d))<1.e-9
        sweep.append([d,design_gap,g6-d,*gap.tolist()])
    write('alignment.csv','offset_um drawing_min_um sample_min_um '+' '.join(f'H{i+1}_at_H6_direction_um' for i in range(8)),sweep)
    # The example permits only parallel axes. No tilt, thermal growth, clamp loading or
    # unconstrained pattern realignment is modelled.
    assert sweep[80][1]==10 and sweep[90][1]==0 and sweep[100][1]==-10
    assert 10.14<sweep[100][2]<10.15
    checks=[]
    for u in range(0,11):
        tags=[status(r[6],u) for r in results]
        checks.append([u,tags.count('Pass'),tags.count('Reject'),tags.count('Recheck'),*tags])
    write('metrology.csv','radial_bound_um pass reject recheck '+' '.join('H'+str(i+1) for i in range(8)),checks)
    print('H6 diameter error (um), H6 gap at zero offset (um), drawing gap (um)',target[6],g6,g0)
    print('Exact, 2 um and 5 um radial bounds',checks[0][:4],checks[2][:4],checks[5][:4])
if __name__=='__main__':run()
