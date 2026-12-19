"""One repeated pitch, in millimetres. Export two separate, touching volumes."""
import cadquery as cq
import numpy as np
box=lambda l,w,h: cq.Workplane('XY').box(l,w,h,centered=False)
metal=box(180,14,12).cut(box(182,4,3).translate((-1,5,6)))
fluid=box(180,4,3).translate((0,5,6))
parts=cq.Compound.makeCompound([metal.val(),fluid.val()])
cq.exporters.export(parts,'lane.step')
volumes=cq.importers.importStep('lane.step').solids().vals()
assert len(volumes)==2 and all(p.isValid() for p in volumes)
for s,V,dims in zip(sorted(volumes,key=lambda p:p.Volume()),[2160,28080],[(180,4,3),(180,14,12)]):
    b=s.BoundingBox()
    np.testing.assert_allclose([b.xlen,b.ylen,b.zlen,s.Volume()],[*dims,V],atol=1e-7)
    print('Verified',dims,V)
