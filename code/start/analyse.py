"""Extract centreline velocity and reattachment length from OpenFOAM ASCII results."""
from pathlib import Path
import csv, re, sys
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.optimize import brentq
from functools import lru_cache

ROOT=Path('runs')
OUT=Path('results')
OUT.mkdir(exist_ok=True)
LAB=np.loadtxt('lab.csv',skiprows=1,delimiter=',')
CASES=['a40','b40','a40half','b40half','a41','b41','a41half','b41half','a40ref','a41ref']

def readlist(text,ncols,dtype=float,faces=False):
    m=re.search(r'\n(\d+)\s*\(\n',text)
    a=text[m.end():text.index('\n)',m.end())]
    if faces: a=a.replace('4(','(')
    b=np.fromstring(a.replace('(',' ').replace(')',' '),sep=' ',dtype=dtype)
    return b.reshape(int(m.group(1)),ncols)

def field(folder):return readlist((folder/'U').read_text(),3)[:,:2]

def imbalance(folder):
    txt=(folder/'phi').read_text()
    flux=[readlist(txt.split(k,1)[1],1).sum() for k in ('inlet','outlet')]
    assert flux[0]<0<flux[1]
    return abs(sum(flux)/flux[0])

@lru_cache(maxsize=4)
def geometry(d):
    root=d/'constant/polyMesh'
    pts=readlist((root/'points').read_text(),3)
    faces=readlist((root/'faces').read_text(),4,int,True)
    owner=readlist((root/'owner').read_text(),1,int)[:,0]
    def ids(k):
        info=(root/'boundary').read_text().split('\n    '+k+'\n',1)[1].split('}',1)[0]
        start=int(re.search(r'startFace\s+(\d+)',info)[1])
        return np.arange(start,start+int(re.search(r'nFaces\s+(\d+)',info)[1]))
    zfaces=ids('ends')
    bottom=zfaces[np.all(pts[faces[zfaces],2]==0,axis=1)]
    order=bottom[np.argsort(owner[bottom])]
    assert np.array_equal(owner[order],np.arange(len(order)))
    unique,numbering=np.unique(faces[order].ravel(),return_inverse=True)
    nodes=pts[unique,:2]
    quads=numbering.reshape(-1,4)[:,::-1]
    xy=nodes[quads]
    # Exact polygon centroid, including curved block transitions (straight cell facets).
    p1=np.roll(xy,-1,axis=1)
    weight=xy[:,:,0]*p1[:,:,1]-xy[:,:,1]*p1[:,:,0]
    assert weight.sum(axis=1).min()>0
    centres=((xy+p1)*weight[:,:,None]).sum(axis=1)/(3*weight.sum(axis=1)[:,None])
    ax=ids('axis')
    assert abs(pts[faces[ax],1]).max()<1e-10
    mid=pts[faces[ax],0].mean(axis=1)
    sel=np.argsort(mid)
    sel=sel[mid[sel]>.5]
    idx=owner[ax[sel]]
    x=mid[sel]
    assert (np.diff(x)>0).all()
    return nodes,quads,centres,x,idx

def crossing(x,u,cubic=False):
    # Skip body stagnation. Accept first negative to positive transition behind cylinder.
    k=np.flatnonzero((u[:-1]<0)&(u[1:]>=0))
    if not len(k):return 0.
    assert len(k)==1
    j=k[0]
    if cubic:return brentq(PchipInterpolator(x,u),x[j],x[j+1])-.5
    return x[j]-.5-u[j]*(x[j+1]-x[j])/(u[j+1]-u[j])

def logstats(d):
    txt=(d/'log.icoFoam').read_text()
    assert txt.strip().endswith('End')
    co=np.array(re.findall('Courant Number mean: [^ ]+ max: (.*)',txt),float)
    steps=np.array(re.findall('^Time = (.*)',txt,flags=re.M),float)
    assert steps[-1]==12 and len(co)==len(steps)
    cs=np.array(re.findall('time step continuity errors : sum local = ([^,]+)',txt),float)
    assert len(cs)==len(co)*2
    mesh=(d/'log.checkMesh').read_text()
    assert 'Mesh OK' in mesh
    stat=lambda key:float(re.search(key+r'\s+([^\s]+)',mesh)[1])
    return [len(steps),round(steps[0],5),co.max(),cs[1::2].max(),stat('Mesh non-orthogonality Max:'),stat('Max skewness ='),stat('Max aspect ratio =')]

def analyse(key):
    d=ROOT/key
    nodes,quads,c,x,idx=geometry(d)
    data,all_u=[],[]
    times=sorted([f for f in d.iterdir() if re.fullmatch(r'\d+(\.\d+)?',f.name) and float(f.name)>0],key=lambda p:float(p.name))
    for tdir in times:
        t=float(tdir.name)
        uv=field(tdir)
        assert len(uv)==len(quads) and np.isfinite(uv).all()
        u=uv[idx,0]
        L=crossing(x,u)
        data.append([t,L,np.interp(2.55,x,u),crossing(x,u,True),imbalance(tdir)])
        if t in LAB[:,0] or t==2.7:
            all_u.extend([t,float(xi),float(ui)] for xi,ui in zip(x,u) if xi<5.3)
    out=np.array(data)
    np.savetxt(OUT/(key+'.csv'),out,delimiter=',',fmt='%.11g',comments='',
        header='t_star,L_over_D,u_over_U_at_2.55D,L_over_D_pchip,flux_imbalance')
    np.savetxt(OUT/(key+'_axis.csv'),all_u,delimiter=',',fmt='%.11g',comments='',
        header='t_star,x_over_D,u_over_U')
    print(key,len(data),np.round(out[np.isin(out[:,0],LAB[:,0]),1],5),flush=True)
    return [key,len(c),2*(x[0]-.5),*logstats(d),out[:,4].max()]

def write(name,headers,rows):
    with open(OUT/name,'w',newline='') as f:
        csv.writer(f).writerows([headers,*rows])

def profiles():
    # Matched stations for mesh-to-mesh comparison only, never measurements.
    stations=np.linspace(.60,5,89)
    table=[]
    for key in ['a40','b40','a40half','b40half']:
        arr=np.loadtxt(OUT/(key+'_axis.csv'),delimiter=',',skiprows=1)
        v=arr[arr[:,0]==2.7]
        assert v[0,1]<stations.min() and v[-1,1]>stations.max()
        table.append(np.interp(stations,v[:,1],v[:,2]))
    write('early.csv',['x_over_D','astra','control','astra_half','control_half'],np.column_stack([stations,*table]))
    print('RMS velocity difference over 89 stations at t*=2.7',np.sqrt(np.mean((table[0]-table[1])**2)))
    print('Max velocity change on halving dt, each grid',*[np.max(abs(a-b)) for a,b in zip(table[:2],table[2:])])

def stats():
    def sample(key):return np.loadtxt(OUT/(key+'.csv'),delimiter=',',skiprows=1)
    def at(key,t,k):return sample(key)[sample(key)[:,0]==t,k].item()
    def lengths(key):
        arr=sample(key)
        a=arr[np.isin(arr[:,0],LAB[:,0])]
        assert np.array_equal(a[:,0],LAB[:,0])
        return a[:,1]
    profiles()
    L={k:lengths(k) for k in CASES}
    write('lengths.csv',['t_star','lab41']+CASES,np.column_stack((LAB,*L.values())))
    rows=[]
    for k in ['a41','b41','a41half','b41half','a41ref']:
        error=L[k]-LAB[:,1]
        rows.append([k,np.sqrt(np.mean(error**2)),abs(error).mean(),abs(error).max(),int(LAB[np.argmax(abs(error)),0]),error[-1]])
    write('errors.csv',['case','rms_D','mae_D','max_abs_D','time_max','final_signed_D'],rows)
    comparisons=[]
    for k,j in [('a40','b40'),('a40','a40half'),('b40','b40half'),('a41','b41'),('a41','a41half'),('b41','b41half'),('a40half','a40ref'),('a41half','a41ref'),('a41','a40')]:
        delta=L[k]-L[j]
        q=(at(k,2.7,2),at(j,2.7,2)) if 'ref' not in j else ('','')
        comparisons.append([k,j,np.sqrt(np.mean(delta**2)),abs(delta).max(),int(LAB[np.argmax(abs(delta)),0]),*q,abs(q[0]-q[1]) if q[0]!='' else ''])
    write('sensitivity.csv',['case1','case2','rms_delta_D','max_delta_D','time_max','u1_2.7','u2_2.7','abs_delta_u'],comparisons)
    print('Max interpolation difference at observation times',max(abs(sample(k)[np.isin(sample(k)[:,0],LAB[:,0]),1]-sample(k)[np.isin(sample(k)[:,0],LAB[:,0]),3]).max() for k in CASES))

if __name__=='__main__':
    items=sys.argv[1:] or CASES
    rows=[analyse(k) for k in items]
    if items==CASES:
        write('checks.csv',['case','cells','first_axial_cell_D','steps','dt_star','max_Co','max_final_local_continuity','max_non_ortho_deg','max_skew','max_aspect','max_flux_imbalance'],rows)
        stats()
