"""Build or reopen DC01 revision B in FreeCAD 1.0. No GUI or embedded macro needed.
Run with the Python interpreter matching the FreeCAD installation, from this directory.
"""
from pathlib import Path
import sys, os, math, csv
sys.path.insert(0, os.environ.get('FREECAD_LIB','/usr/lib/freecad/lib'))
import FreeCAD as App
import Part

HERE=Path(__file__).resolve().parent
CAD=HERE/'DC01_B.FCStd'
def build():
    d=App.newDocument('DC01_B')
    d.Label='DC01 B   |   Server cold plate'
    v=d.addObject('App::VarSet','Dimensions')
    v.Label='Dimensions   |   edit in mm'
    def length(name,value,group,description):
        v.addProperty('App::PropertyLength',name,group,description)
        setattr(v,name,value)
    for name,value,helptext in [
        ('PlateLength',180,'180 ±0.10. X starts on C.'),
        ('PlateWidth',100,'100 ±0.10. Y starts on B.'),
        ('BaseHeight',9,'9 ±0.04 before joining. A at Z = 0.'),
        ('LidHeight',3,'3 ±0.03 before joining.'),
        ('Lift',0,'View only. Set to zero for the joined pair.')]:
        length(name,value,'01   Envelope',helptext)
    length('GrooveWidth',4,'02   Passages','Common width 4 ±0.03')
    length('GrooveDepth',3,'02   Passages','Common depth 3 ±0.02 from top of base')
    for i in range(6):
        length('SlotY'+str(i+1),15+14*i,'02   Passages','Centre from B. Independent ±0.05.')
    length('BoreDiameter',5,'03   Pattern','Eight holes, 5.00 to 5.10. No position bonus.')
    for i,x in enumerate([12,64,116,168]):
        length('ColumnX'+str(i+1),x,'03   Pattern','Basic dimension from C')
    for j,y in enumerate([5,95]):
        length('RowY'+str(j+1),y,'03   Pattern','Basic dimension from B')
    def make(kind,name,bindings):
        obj=d.addObject('Part::'+kind,name)
        for key,expr in bindings.items():
            obj.setExpression('Placement.Base.'+key if key in ('x','y','z') else key,expr)
        return obj
    def block(name,height,z):
        return make('Box',name,dict(Length='Dimensions.PlateLength',Width='Dimensions.PlateWidth',Height=height,z=z))
    base=block('BaseStock','Dimensions.BaseHeight','0 mm')
    cover=block('LidStock','Dimensions.LidHeight','Dimensions.BaseHeight + Dimensions.Lift')
    slots=[]
    for n in range(1,7):
        slots.append(make('Box','Groove'+str(n),dict(
            Length='Dimensions.PlateLength + 2 mm',Width='Dimensions.GrooveWidth',
            Height='Dimensions.GrooveDepth + 1 mm',x='-1 mm',
            y='Dimensions.SlotY'+str(n)+' - Dimensions.GrooveWidth / 2',
            z='Dimensions.BaseHeight - Dimensions.GrooveDepth')))
    def cutters(label,lid):
        cuts=[] if lid else list(slots)
        for i in range(8):
            cuts.append(make('Cylinder',label+'Drill'+str(i+1),dict(
                Radius='Dimensions.BoreDiameter / 2',
                Height='Dimensions.BaseHeight + Dimensions.Lift + Dimensions.LidHeight + 2 mm',
                x='Dimensions.ColumnX'+str(1+i%4),y='Dimensions.RowY'+str(1+i//4),z='-1 mm')))
        c=make('Compound',label+'Tools',{})
        c.Links=cuts
        return c
    for name,label,stock,lid in [('PlateBase','01   Channel base',base,False),('Cover','02   Cover',cover,True)]:
        tools=cutters(name,lid)
        obj=make('Cut',name,{})
        obj.Base=stock
        obj.Tool=tools
        obj.Refine=True
        obj.Label=label
    d.recompute()
    for obj in d.Objects:
        obj.Visibility=obj.Name in ('Dimensions','PlateBase','Cover')
    d.recompute()
    d.saveAs(str(CAD))
    App.closeDocument(d.Name)

def same(x,y,tol=1.e-6):
    assert abs(x-y)<tol,(x,y)
def check(d,tag,record,step=None):
    d.recompute()
    for obj in d.Objects:
        assert 'Invalid' not in obj.State,(obj.Name,obj.State)
    v=d.Dimensions
    L,W,H,T,lift,w,h,D=[getattr(v,n).Value for n in
          'PlateLength PlateWidth BaseHeight LidHeight Lift GrooveWidth GrooveDepth BoreDiameter'.split()]
    xs=[getattr(v,'ColumnX'+str(k)).Value for k in range(1,5)]
    ys=[getattr(v,'RowY'+str(k)).Value for k in range(1,3)]
    slots=[getattr(v,'SlotY'+str(k)).Value for k in range(1,7)]
    parts=[d.PlateBase.Shape,d.Cover.Shape]
    for i,(part,z,t) in enumerate(zip(parts,[0,H+lift],[H,T])):
        assert part.isValid() and len(part.Solids)==1
        bb=part.BoundBox
        for actual,expect in zip([bb.XMin,bb.YMin,bb.ZMin,bb.XLength,bb.YLength,bb.ZLength],[0.,0.,z,L,W,t]):
            same(actual,expect)
        volume=(L*W-8*math.pi*(D/2)**2)*t-(0 if i else 6*L*w*h)
        same(part.Volume,volume,1.e-5)
        faces=[f for f in part.Faces if isinstance(f.Surface,Part.Cylinder)]
        assert len(faces)==8
        for x in xs:
            for y in ys:
                f=min(faces,key=lambda q:math.hypot(q.CenterOfMass.x-x,q.CenterOfMass.y-y))
                same(f.CenterOfMass.x,x)
                same(f.CenterOfMass.y,y)
                same(f.Surface.Radius,D/2)
                same(f.Area,math.pi*D*t)
        if step:
            old=step[i]
            same(part.cut(old).Volume+old.cut(part).Volume,0.,1.e-5)
    same(parts[0].common(parts[1]).Volume,0.)
    floors=[f for f in parts[0].Faces if abs(f.CenterOfMass.z-(H-h))<1.e-6 and abs(f.Area-L*w)<1.e-6]
    assert len(floors)==6
    for y,f in zip(slots,sorted(floors,key=lambda f:f.CenterOfMass.y)):
        same(y,f.CenterOfMass.y)
        same(f.BoundBox.YLength,w)
    rib=min(y-x-w for x,y in zip(slots,slots[1:]))
    edge=min(xs[0],W-ys[1],ys[0],L-xs[-1])-D/2
    assert min(rib,H-h,edge)>0
    record.append([tag,L,W,H,T,lift,w,h,D,slots[0],slots[1],H-h,rib,edge,parts[0].Volume,parts[1].Volume])

def verify():
    s=Part.Shape()
    s.read(str(HERE.parent/'assembly.step'))
    ref=sorted(s.Solids,key=lambda p:-p.Volume)
    assert len(ref)==2
    d=App.openDocument(str(CAD))
    assert {o.Name for o in d.Objects if o.Visibility and hasattr(o,'Shape')}=={'PlateBase','Cover'}
    rows=[]
    check(d,'nominal',rows,ref)
    v=d.Dimensions
    v.PlateLength=179.9
    v.PlateWidth=99.9
    v.BaseHeight=8.96
    v.LidHeight=2.97
    v.BoreDiameter=5.10
    v.GrooveDepth=3.02
    v.GrooveWidth=4.03
    v.SlotY1=15.05
    v.SlotY2=28.95
    check(d,'thin_floor_and_rib',rows)
    same(rows[-1][11],5.94)
    same(rows[-1][12],9.87)
    v.PlateLength=180.1
    v.PlateWidth=100.1
    v.BaseHeight=9.04
    v.LidHeight=3.03
    v.BoreDiameter=5
    v.GrooveDepth=2.98
    v.GrooveWidth=3.97
    v.SlotY1=14.95
    v.SlotY2=29.05
    check(d,'small_passages',rows)
    v.Lift=15
    check(d,'open_view_only',rows)
    App.closeDocument(d.Name)  # discard the trial edits
    d=App.openDocument(str(CAD))
    check(d,'reopened_nominal',rows,ref)
    App.closeDocument(d.Name)
    with (HERE/'geometry_checks.csv').open('w',newline='') as out:
        w=csv.writer(out)
        w.writerow('case length_mm width_mm base_mm lid_mm lift_mm groove_width_mm groove_depth_mm bore_mm S1_mm S2_mm floor_mm min_rib_mm edge_at_basic_mm base_mm3 lid_mm3'.split())
        w.writerows([[r[0]]+[round(a,8) for a in r[1:]] for r in rows])
    print('DC01 B: five rebuild checks passed. Two solids match the reference STEP.')

if __name__=='__main__':
    if '--build' in sys.argv:build()
    verify()
