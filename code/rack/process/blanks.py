"""DC01 B. Editable process model before the two pieces are drilled.
Run with the Python interpreter paired with FreeCAD 1.0. Use --build to replace exports.
The assembled position is used for comparison only. No cutter compensation is implied.
"""
import os,sys,csv,math
from pathlib import Path
sys.path.insert(0,os.environ.get('FREECAD_LIB','/usr/lib/freecad/lib'))
import FreeCAD as App
import Part
root=Path(__file__).resolve().parent
fc=root/'BeforeDrilling.FCStd'
step=root/'BeforeDrilling.step'
def build():
    doc=App.newDocument('DC01_Op10')
    doc.Label='DC01 B   |   Before drilling'
    v=doc.addObject('App::VarSet','Dimensions')
    def prop(name,val,group,helptext):
        v.addProperty('App::PropertyLength',name,group,helptext)
        setattr(v,name,val)
    for key,val in [('PlateLength',180),('PlateWidth',100),('BaseHeight',9),('LidHeight',3),('Lift',0)]:
        prop(key,val,'01   Envelope','Millimetres. Set Lift to zero for nominal export.')
    def box(name,**bind):
        obj=doc.addObject('Part::Box',name)
        for key,expr in bind.items():
            obj.setExpression(('Placement.Base.' if key in ('x','y','z') else '')+key,expr)
        return obj
    plan=dict(Length='Dimensions.PlateLength',Width='Dimensions.PlateWidth')
    solid=box('Stock',**plan,Height='Dimensions.BaseHeight')
    cover=box('UndrilledCover',**plan,Height='Dimensions.LidHeight',z='Dimensions.BaseHeight + Dimensions.Lift')
    for i in range(1,7):
        num=str(i)
        prop('Centre'+num,15+14*(i-1),'02   Centres','Y ordinate from the long side')
        prop('Width'+num,4,'03   Widths','Ideal rectangular passage')
        prop('Depth'+num,3,'04   Depths','Physical depth from the local land before joining')
        slot=box('Groove'+num,Length='Dimensions.PlateLength + 2 mm',
                 Width='Dimensions.Width'+num,Height='Dimensions.Depth'+num+' + 1 mm',
                 x='-1 mm',y='Dimensions.Centre'+num+' - Dimensions.Width'+num+' / 2',
                 z='Dimensions.BaseHeight - Dimensions.Depth'+num)
        cut=doc.addObject('Part::Cut','UndrilledBase' if i==6 else 'Mill'+num)
        cut.Base=solid
        cut.Tool=slot
        cut.Refine=True
        solid=cut
    for obj in doc.Objects:obj.Visibility=obj in (v,solid,cover)
    doc.recompute()
    doc.saveAs(str(fc))
    Part.Compound([solid.Shape.Solids[0],cover.Shape.Solids[0]]).exportStep(str(step))
    App.closeDocument(doc.Name)
def read(p):
    v=Part.Shape()
    v.read(str(p))
    assert len(v.Solids)==2
    return sorted(v.Solids,key=lambda s:-s.Volume)
def same(a,b,tol=1e-6):
    assert abs(a-b)<tol,(a,b)
def compare(a,b):
    err=a.cut(b).Volume+b.cut(a).Volume
    same(err,0,1e-5)
    return err
def check(d,name,rows,nominal=False):
    d.recompute()
    v=d.Dimensions
    L,W,B,T,lift=[getattr(v,k).Value for k in ('PlateLength','PlateWidth','BaseHeight','LidHeight','Lift')]
    y,w,h=[[getattr(v,k+str(i)).Value for i in range(1,7)] for k in ['Centre','Width','Depth']]
    body,lid=d.UndrilledBase.Shape,d.UndrilledCover.Shape
    for s,z,t in ((body,0,B),(lid,B+lift,T)):
        assert s.isValid() and len(s.Solids)==1
        assert all(isinstance(f.Surface,Part.Plane) for f in s.Faces)
        q=s.BoundBox
        for a,b in zip([q.XMin,q.YMin,q.ZMin,q.XLength,q.YLength,q.ZLength],[0,0,z,L,W,t]):same(a,b)
    same(body.common(lid).Volume,0)
    same(body.Volume,L*(W*B-sum(i*j for i,j in zip(w,h))))
    same(lid.Volume,L*W*T)
    floors=sorted([f for f in body.Faces if f.BoundBox.ZLength<1e-8 and 0.01<f.CenterOfMass.z<B-.01],key=lambda f:f.CenterOfMass.y)
    assert len(floors)==6
    for i,floor in enumerate(floors):
        same(floor.BoundBox.XLength,L)
        same(floor.CenterOfMass.y,y[i])
        same(floor.BoundBox.YLength,w[i])
        same(B-floor.CenterOfMass.z,h[i])
    rib=min(y[i+1]-y[i]-(w[i]+w[i+1])/2 for i in range(5))
    assert min(B-max(h),rib,y[0]-w[0]/2,W-y[-1]-w[-1]/2)>0
    before=after=''
    if nominal:
        ref=read(step)
        final=read(root.parent/'assembly.step')
        before=after=0
        for s,a,b in zip([body,lid],ref,final):
            before+=compare(a,s)
            for x in (12,64,116,168):
                for yy in (5,95):
                    s=s.cut(Part.makeCylinder(2.5,14,App.Vector(x,yy,-1)))
            after+=compare(s,b)
    rows.append([name,L,W,B,T,lift,*h,*w,*y,B-max(h),rib,body.Volume,lid.Volume,before,after])
def verify():
    rows=[]
    d=App.openDocument(str(fc))
    check(d,'nominal',rows,True)
    v=d.Dimensions
    v.PlateLength=179.9;v.PlateWidth=99.9;v.BaseHeight=8.96;v.LidHeight=2.97
    v.Centre1=15.05;v.Centre2=28.95
    for i in range(1,7):
        setattr(v,'Width'+str(i),4.03)
        setattr(v,'Depth'+str(i),3.013)
    check(d,'deep_grooves',rows)
    same(rows[-1][-6],5.947);same(rows[-1][-5],9.87)
    v.Width1=3.97;v.Depth1=2.987
    check(d,'one_shallow',rows)
    v.Lift=12
    check(d,'exploded_view',rows)
    App.closeDocument(d.Name)
    d=App.openDocument(str(fc))
    check(d,'nominal_reopened',rows,True)
    App.closeDocument(d.Name)
    with (root/'solids.csv').open('w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow('case length_mm width_mm base_mm cover_mm lift_mm'.split()+
          [k+str(i)+'_mm' for k in ['depth','width','centre'] for i in range(1,7)]+
          'floor_mm rib_mm base_mm3 lid_mm3 before_difference_mm3 drilled_difference_mm3'.split())
        for row in rows:writer.writerow([round(v,9) if isinstance(v,float) else v for v in row])
    print('Five CAD cases passed. Nominal solids agree before and after drilling.')
if __name__=='__main__':
    if '--build' in sys.argv:build()
    verify()
