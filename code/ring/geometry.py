"""WR01. Dimensions in mm. Machine from free dimensions. Fitted shape is a model output."""
from pathlib import Path
import math
import cadquery as cq
import numpy as np
import ezdxf
from design import nominal,evaluate,cylinder,E2,nu2
def make(ro,ri,h,z=0):
    wp=cq.Workplane('XY').circle(ro)
    if ri:wp=wp.circle(ri)
    return wp.extrude(h).translate((0,0,z)).val()
def build():
    i,o,j,k,r,L=nominal()
    values=evaluate(nominal(),0);p=values[1]
    interface=j/2+cylinder(j/2,j/2,k/2,p,0,E2,nu2)[0]
    edge=k/2+cylinder(k/2,j/2,k/2,p,0,E2,nu2)[0]
    free=[(o/2,i/2,L,0),(k/2,j/2,L,0),(r/2,0,60,-15)]
    fitted=[(interface,values[2]/2,L,0),(edge,interface,L,0),free[2]]
    # Free parts are separated in x. No solids overlap in either file.
    for label,dims,shift in [('free',free,[-90,0,90]),('fitted',fitted,[0,0,0])]:
        parts=[make(*q).translate((s,0,0)) for q,s in zip(dims,shift)]
        cq.exporters.export(cq.Compound.makeCompound(parts),label+'.step')
        read=cq.importers.importStep(label+'.step').solids().vals()
        assert len(read)==3 and all(q.isValid() for q in read)
        for (ro,ri,length,z),q,x in zip(dims,read,shift):
            box=q.BoundingBox()
            np.testing.assert_allclose([box.xlen,box.ylen,box.zlen,box.zmin,q.Center().x],[2*ro,2*ro,length,z,x],atol=1.e-6)
            V=math.pi*length*(ro*ro-ri*ri)
            np.testing.assert_allclose(q.Volume(),V,rtol=1e-9)
            print(label,'OD',2*ro,'ID',2*ri,'volume',V)
        for a in range(3):
            for b in range(a):
                assert read[a].intersect(read[b]).Volume()<1e-6
        if label=='fitted':
            folder=Path('render');folder.mkdir(exist_ok=True)
            for j,part in enumerate(parts):
                part.exportStl(str(folder/f'part{j}.stl'),tolerance=.002,angularTolerance=.025,relative=False)
    doc=ezdxf.new('R2010',units=4);m=doc.modelspace()
    # Front view in x,y. Axial sections sit below the front views.
    for x,(ro,ri,h,z),tag in zip([-90,0,90],free,['RING','HUB','LAND']):
        doc.layers.add(tag,color={'RING':2,'HUB':4,'LAND':7}[tag]);opt={'layer':tag}
        for r in [ro,ri]:
            if r:m.add_circle((x,0),r,dxfattribs=opt)
        # Each side of a hollow section has its own closed outline.
        strips=[(x-ro,x-ri),(x+ri,x+ro)] if ri else [(x-ro,x+ro)]
        for left,right in strips:
            m.add_lwpolyline([(left,-55-h),(right,-55-h),(right,-55),(left,-55)],close=True,dxfattribs=opt)
    doc.saveas('profiles.dxf')
    doc=ezdxf.readfile('profiles.dxf')
    assert doc.units==4 and not doc.audit().has_errors and len(doc.modelspace().query('CIRCLE'))==5
    sections=doc.modelspace().query('LWPOLYLINE')
    assert len(sections)==5 and all(item.closed for item in sections)
    for (ro,ri,h,z),tag in zip(free,['RING','HUB','LAND']):
        area=0.
        for item in sections:
            if item.dxf.layer!=tag:continue
            u,v=np.asarray(item.get_points('xy')).T
            area+=abs(u@np.roll(v,-1)-v@np.roll(u,-1))/2
        np.testing.assert_allclose(area,2*(ro-ri)*h,rtol=1.e-10)
if __name__=='__main__':build()
