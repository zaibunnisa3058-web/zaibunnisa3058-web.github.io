"""CadQuery source, mm. Run from this folder. Holes are machined through the joined pair."""
import math
from pathlib import Path
import cadquery as cq
import numpy as np
import ezdxf
from design import X,Y,L,W,B,T,w,h,holes,channels,diameter

def plate():
    def box(x,y,z):return cq.Workplane('XY').box(x,y,z,centered=False)
    base=box(L,W,B)
    for y in channels:
        base=base.cut(box(L+2,w,h).translate((-1,y-w/2,B-h)))
    lid=box(L,W,T).translate((0,0,B))
    for x,y in holes:
        bore=cq.Workplane('XY').circle(diameter/2).extrude(B+T+2).translate((x,y,-1))
        base=base.cut(bore)
        lid=lid.cut(bore)
    return [base.val(),lid.val()]
def verify(parts):
    assert len(parts)==2
    for i,(part,t) in enumerate(zip(parts,[B,T])):
        assert part.isValid()
        b=part.BoundingBox()
        np.testing.assert_allclose([b.xmin,b.ymin,b.zmin,b.xlen,b.ylen,b.zlen],[0,0,B*i,L,W,t],atol=1e-6)
        theory=L*W*t-len(holes)*math.pi*(diameter/2)**2*t
        if not i: theory-=L*w*h*len(channels)
        np.testing.assert_allclose(part.Volume(),theory,atol=1e-5,rtol=1.e-10)
        cyl=[f for f in part.Faces() if f.geomType()=='CYLINDER']
        assert len(cyl)==8
        for x,y in holes:
            face=min(cyl,key=lambda f:math.dist(f.Center().toTuple()[:2],(x,y)))
            np.testing.assert_allclose([*face.Center().toTuple()[:2],face.Area()],[x,y,math.pi*diameter*t],atol=1e-6)
        if not i:
            floors=[f for f in part.Faces() if abs(f.Center().z-(B-h))<1.e-6 and abs(f.Area()-L*w)<1e-5]
            assert len(floors)==6
            np.testing.assert_allclose(sorted(f.Center().y for f in floors),channels,atol=1e-6)
        print('passed',i,'volume mm3',part.Volume(),'through holes',len(cyl))
    assert parts[0].intersect(parts[1]).Volume()<1.e-6
def dxf():
    doc=ezdxf.new('R2010',units=4)
    for name,col in [('OUTLINE',7),('GROOVES',4),('HOLES',3),('LID',2)]:doc.layers.add(name,color=col)
    m=doc.modelspace()
    def rect(x,y,width,height,layer):
        m.add_lwpolyline([(x,y),(x+width,y),(x+width,y+height),(x,y+height)],close=True,dxfattribs={'layer':layer})
    for d,layer in [(0,'OUTLINE'),(200,'LID')]:
        rect(d,0,L,W,layer)
        for x,y in holes:m.add_circle((x+d,y),diameter/2,dxfattribs={'layer':'HOLES'})
    for y in channels:rect(0,y-w/2,L,w,'GROOVES')
    doc.saveas('profiles.dxf')
    doc=ezdxf.readfile('profiles.dxf')
    assert doc.units==4 and not doc.audit().has_errors and len(doc.modelspace().query('CIRCLE'))==16
if __name__=='__main__':
    parts=plate()
    cq.exporters.export(cq.Compound.makeCompound(parts),'assembly.step')
    read=cq.importers.importStep('assembly.step').solids().vals()
    verify(sorted(read,key=lambda q:-q.Volume()))
    dxf()
    folder=Path('render');folder.mkdir(exist_ok=True)
    for item,part in enumerate(parts):
        part.exportStl(str(folder/f'part{item}.stl'),tolerance=.005,angularTolerance=.08,relative=False)
