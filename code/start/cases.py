"""Generate and run an impulsively started cylinder case. OpenFOAM v1912."""
from pathlib import Path
import os, argparse, math, subprocess, time
from collections import defaultdict

def header(name,cls='dictionary'):
    return f'FoamFile\n{{\n    version 2.0;\n    format ascii;\n    class {cls};\n    object {name};\n}}\n\n'

def mesh(grading,factor=1):
    # Hex block order: radial then counterclockwise; x then y in the outer strips.
    R,L,T,A,B,C = (round(factor*k) for k in (32,16,32,50,110,24))
    radial,upstream,downstream,top = grading
    vertices,blocks,arcs=[],[],[]
    boundary=defaultdict(list)
    def point(x,y):
        p=(round(x,14),round(y,14))
        if p not in vertices: vertices.append(p)
        return vertices.index(p)*2
    def string(seq):return '('+' '.join(map(str,seq))+')'
    def block(q,nx,ny,gx,gy,patches):
        upper=[i+1 for i in q]
        blocks.append('hex '+string(q+upper)+f' ({nx} {ny} 1) simpleGrading ({gx:.13g} {gy:.13g} 1)')
        boundary['ends'] += [q[::-1],upper]
        for j,patch in enumerate(patches):
            if patch:
                a,b=q[j],q[(j+1)%4]
                boundary[patch].append([a,b,b+1,a+1])
    def circle(t):return (.5*math.cos(t),.5*math.sin(t))
    theta=[0,math.pi/4,3*math.pi/4,math.pi]
    surface=[point(*circle(t)) for t in theta]
    corners=[point(1,0),point(1,1),point(-1,1),point(-1,0)]
    for i,n in enumerate([L,T,L]):
        block([surface[i],corners[i],corners[i+1],surface[i+1]],R,n,radial,1,
              ['axis' if i==0 else '', '', 'axis' if i==2 else '', 'cylinder'])
        m=circle(.5*(theta[i]+theta[i+1]))
        for z in (0,1):
            arcs.append(f'arc {surface[i]+z} {surface[i+1]+z} '+string([*m,z*.1]))
    X=[-10,-1,1,22]
    for j,(y0,y1,ny,gy) in enumerate(((0,1,L,1),(1,1/.14,C,top))):
        for i,(nx,gx) in enumerate([(A,1/upstream),(T,1),(B,downstream)]):
            if j==0 and i==1: continue
            x0,x1=X[i:i+2]
            q=[point(x0,y0),point(x1,y0),point(x1,y1),point(x0,y1)]
            block(q,nx,ny,gx,gy,['axis' if j==0 else '', 'outlet' if i==2 else '',
                                  'lid' if j else '', 'inlet' if i==0 else ''])
    types={'inlet':'patch','outlet':'patch','lid':'wall','axis':'symmetryPlane','cylinder':'wall','ends':'empty'}
    points=[string([x,y,z]) for x,y in vertices for z in (0,.1)]
    patches=[f'{k} {{ type {t}; faces ( ' + ' '.join(map(string,boundary[k]))+' ); }' for k,t in types.items()]
    data='convertToMeters 1;\n'
    for k,items in [('vertices',points),('blocks',blocks),('edges',arcs),('boundary',patches)]:
        data+=k+'\n(\n    '+'\n    '.join(items)+'\n);\n'
    return data+'mergePatchPairs ();\n'

def generate(d,design,dt,re,end,factor,interval):
    for k in ('system','constant','0'):(d/k).mkdir(exist_ok=True,parents=True)
    def put(key,body,kind='dictionary'):
        (d/key).write_text(header(key.split('/')[-1],kind)+body.strip()+'\n')
    grading=(9,8,10,10) if design=='graded' else (4,4,4,4)
    put('system/blockMeshDict',mesh(grading,factor))
    put('constant/transportProperties',f'nu [0 2 -1 0 0 0 0] {1/re:.16g};')
    assert abs(interval/dt-round(interval/dt))<1.e-7
    put('system/controlDict',f"""
application     icoFoam;
startFrom       startTime;
startTime       0;
stopAt          endTime;
endTime         {end};
deltaT          {dt};
writeControl    timeStep;
writeInterval   {round(interval/dt)};
writeFormat     ascii;
writePrecision  12;
writeCompression off;
timeFormat      general;
timePrecision   9;
runTimeModifiable false;
""")
    put('system/fvSchemes',"""
ddtSchemes           { default backward; }
gradSchemes          { default Gauss linear; }
divSchemes           { default none; div(phi,U) Gauss linear; }
laplacianSchemes     { default Gauss linear corrected; }
interpolationSchemes { default linear; }
snGradSchemes        { default corrected; }
fluxRequired         { default no; p; Phi; }
""")
    put('system/fvSolution',"""
solvers
{
    p { solver GAMG; smoother GaussSeidel; tolerance 1e-9; relTol 0.02; }
    pFinal { $p; relTol 0; }
    Phi { solver GAMG; smoother GaussSeidel; tolerance 1e-10; relTol 0; }
    U { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-10; relTol 0; }
}
PISO { nCorrectors 2; nNonOrthogonalCorrectors 1; }
potentialFlow { nNonOrthogonalCorrectors 8; }
""")
    put('0/U',"""
dimensions [0 1 -1 0 0 0 0];
internalField uniform (1 0 0);
boundaryField
{
    inlet    { type fixedValue; value uniform (1 0 0); }
    lid      { type fixedValue; value uniform (1 0 0); }
    cylinder { type fixedValue; value uniform (0 0 0); }
    outlet   { type zeroGradient; }
    axis     { type symmetryPlane; }
    ends     { type empty; }
}""",'volVectorField')
    put('0/p',"""
dimensions [0 2 -2 0 0 0 0];
internalField uniform 0;
boundaryField
{
    inlet    { type zeroGradient; }
    lid      { type zeroGradient; }
    cylinder { type zeroGradient; }
    outlet   { type fixedValue; value uniform 0; }
    axis     { type symmetryPlane; }
    ends     { type empty; }
}""",'volScalarField')

def run(d):
    for cmd in ('blockMesh','checkMesh','potentialFoam -initialiseUBCs -writePhi','icoFoam'):
        started=time.monotonic()
        log=d/('log.'+cmd.split()[0])
        with log.open('w') as f:
            rc=subprocess.run(cmd.split(),cwd=d,env={**os.environ,'PWD':str(d.resolve())},stdout=f,stderr=subprocess.STDOUT).returncode
        if rc or (cmd=='checkMesh' and 'Mesh OK' not in log.read_text()):
            raise RuntimeError(log.read_text()[-1050:])
        print(d,cmd,round(time.monotonic()-started,2),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('folder',type=Path)
    p.add_argument('--mesh',choices=['graded','control'],default='graded')
    p.add_argument('--re',type=float,default=40.)
    p.add_argument('--dt',type=float,default=.005)
    p.add_argument('--end',type=float,default=12.)
    p.add_argument('--scale',type=float,default=1.)
    p.add_argument('--interval',type=float,default=.1)
    p.add_argument('--write-only',action='store_true')
    a=p.parse_args()
    if a.folder.exists():p.error('Use a new case directory')
    generate(a.folder,a.mesh,a.dt,a.re,a.end,a.scale,a.interval)
    if not a.write_only:run(a.folder)
