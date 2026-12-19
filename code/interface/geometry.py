"""TI01. Six bodies of a thermal pad test fixture. Millimetres."""
from pathlib import Path
import cadquery as cq
import ezdxf
import numpy as np
from math import pi
import csv
# label, material description, position of the low corner, assembled extents
parts=[
 ('Bed','Aluminium',(0,0,0),(124,64,6)),
 ('Left stop','Steel',(12,0,6),(14,64,6.8)),
 ('Right stop','Steel',(98,0,6),(14,64,6.8)),
 ('Heater proxy','Copper',(42,12,6),(40,40,6)),
 ('Thermal pad','Compliant material',(43,13,12),(38,38,.80)),
 ('Cooling lid','Aluminium',(12,0,12.8),(100,64,6))]
holes=[(x,y) for y in (10,54) for x in (6,118)]
def make(part):
    name,_,origin,size=part
    obj=cq.Workplane('XY').box(*size,centered=False).translate(origin)
    if name=='Bed':
        for x,y in holes:obj=obj.cut(cq.Workplane('XY').center(x,y).circle(2.6).extrude(8).translate((0,0,-1)))
    return obj.val()
def check(shapes):
    assert len(shapes)==6
    for i,(s,(name,_,origin,size)) in enumerate(zip(shapes,parts)):
        b=s.BoundingBox()
        assert s.isValid()
        np.testing.assert_allclose([b.xmin,b.ymin,b.zmin,b.xlen,b.ylen,b.zlen],[*origin,*size],atol=1e-7,rtol=0)
        v=np.prod(size)-(4*pi*2.6**2*6 if i==0 else 0)
        np.testing.assert_allclose(v,s.Volume(),rtol=1.e-10)
        for j in range(i):assert s.intersect(shapes[j]).Volume()<1.e-6
        print(name,round(v,6),'mm3')
    faces=[f for f in shapes[0].Faces() if f.geomType()=='CYLINDER']
    assert len(faces)==4
    for x,y in holes:
        assert any(np.allclose(f.Center().toTuple(),[x,y,3]) and abs(f.Area()-pi*5.2*6)<1.e-6 for f in faces)
    for lower,upper in [(0,1),(0,2),(0,3),(3,4),(4,5),(1,5),(2,5)]:
        assert shapes[lower].distance(shapes[upper])<1e-7
def profiles():
    doc=ezdxf.new('R2010',units=4)
    m=doc.modelspace()
    for i,(_,_,_,(w,h,_)) in enumerate(parts):
        x,y=[(0,0),(140,0),(170,0),(200,0),(255,0),(0,85)][i]
        name='ITEM_'+str(i+1);doc.layers.add(name,color=i+1)
        m.add_lwpolyline([(x,y),(x+w,y),(x+w,y+h),(x,y+h)],close=True,dxfattribs={'layer':name})
    for x,y in holes:m.add_circle((x,y),2.6,dxfattribs={'layer':'ITEM_1'})
    doc.saveas('profiles.dxf')
    doc=ezdxf.readfile('profiles.dxf')
    assert not doc.audit().has_errors and doc.units==4
    outlines=doc.modelspace().query('LWPOLYLINE')
    assert len(outlines)==6 and all(z.closed for z in outlines)
    assert len(doc.modelspace().query('CIRCLE'))==4
if __name__=='__main__':
    solids=[make(q) for q in parts]
    cq.exporters.export(cq.Compound.makeCompound(solids),'assembly.step')
    check(cq.importers.importStep('assembly.step').solids().vals())
    profiles()
    with open('parts.csv','w',newline='') as f:
        out=csv.writer(f)
        out.writerow('item part material x_mm y_mm z_mm length_mm width_mm installed_mm free_mm'.split())
        for i,(name,mat,o,size) in enumerate(parts):
            out.writerow([i+1,name,mat,*o,*size,1 if i==4 else size[2]])
    Path('render').mkdir(exist_ok=True)
    for i,obj in enumerate(solids):obj.exportStl(f'render/part{i}.stl',tolerance=.004,angularTolerance=.08,relative=False)
