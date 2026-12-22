"""DC01 B, process supplement P1. Rebuild sheets from the checked geometry.
Run in code/rack/process in the full archive. No coordinates are obtained from images.
"""
from pathlib import Path
import sys,csv,math
import ezdxf
from ezdxf.enums import TextEntityAlignment
import numpy as np
import cadquery as cq
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.units import mm
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
import drawings as g
sys.path.insert(0,str(HERE.parent))
from design import channels,L,W,B,T,w,h
from depth_check import E,J
from drawings import tx,line,dim,rect,tip,gr,axis,note,leader,label,ink,mut,teal,rule,fill,steel
def rows(file):
    with (HERE/file).open() as f:return list(csv.DictReader(f))
cad=rows('solids.csv')[0]
limits=rows('readings.csv')
r=max(int(row['reading_half_um']) for row in limits if row['depth_ok']=='1')
assert r==10 and (E,J)==(3,7) and (L,W,B,T,w,h)==(180,100,9,3,4,3)
xs=[12,90,168]
paths=sorted(cq.importers.importStep(str(HERE/'BeforeDrilling.step')).solids().vals(),key=lambda s:-s.Volume())
assert len(paths)==2
for p,vol in zip(paths,['base_mm3','lid_mm3']):
    assert p.isValid() and abs(p.Volume()-float(cad[vol]))<1e-6
    assert all(f.geomType()=='PLANE' for f in p.Faces())
floors=sorted([f for f in paths[0].Faces() if abs(f.Center().z-(B-h))<1e-7 and abs(f.Area()-L*w)<1e-6],key=lambda a:a.Center().y)
assert len(floors)==6
ys=[p.Center().y for p in floors]
np.testing.assert_allclose(ys,channels,atol=1e-7)
def title(n,name,subtitle,scale):
    c.setPageSize((420*mm,297*mm));c.scale(mm,mm)
    rect(8,8,404,281,ink,.4)
    line(8,264,412,264,.38);line(8,32,412,32,.4)
    tx(17,278,name,6.35,True);tx(17,269,subtitle,3.5,False,mut,limit=288)
    tx(402,278,'DC01   /   B     +     P1',5.1,True,teal,'r')
    tx(402,269,'PROCESS REVIEW     /     '+str(n)+' OF 2',3.4,True,ink,'r')
    for x in [104,191,267,357]:line(x,8,x,32,.3)
    for x,k,v in [(15,'ZAIB NUMERICS','Zaib Un Nisa, PhD'),(111,'UNITS    /    REFERENCE','mm    /    20 °C'),(198,'A3    /    DO NOT SCALE',scale),(274,'STATUS','Proposed inspection plan'),(364,'ISSUED','21 Dec 2026')]:
        tx(x,23.3,k,2.8,True,teal);tx(x,14.7,v,3.6,True)
def base_sheet():
    title(1,'Grooved base    /    before joining','Part 01    /    One aluminium plate. The finished assembly drawing controls. The eight holes are drilled after joining.','1:1')
    label(19,248,'01    PLAN    /    GROOVE FACE UP')
    x,y=48,112
    rect(x,y,L,W,ink,.46,fill)
    dim(x,y+W,x+L,y+W,17,'180.00 ±0.10  FINISHED')
    dim(x,y,x,y+W,17,'100.00 ±0.10  FINISHED')
    for n,cy in enumerate(ys):
        pos=y+cy
        rect(x,pos-w/2,L,w,mut,.28,'#ffffff')
        axis(x-3,pos,x+L+4,pos)
        tx(x+L+7,pos-1.1,'S'+str(n+1),3.2,True,teal)
        for station in xs:g.circ(x+station,pos,.74,teal,.22,teal)
    for j,s in enumerate(xs):
        tx(x+s,y+93,'X = '+str(s),3.1,True,teal,'c')
        for v in (y+7,y+88):line(x+s,v,x+s,v+4,.26,teal)
    tx(48,102,'Y from the lower long edge. X from the left end. Dots mark proposed depth readings.',3.32,False,mut)
    tx(48,95,'Use the same physical edges for the datum transfer after joining. See sheet 2.',3.32,False,mut)
    label(19,81,'02    LONG EDGE VIEW    /    BEFORE DRILLING')
    rect(x,57,L,B,ink,.4,fill)
    line(x,57+B-h,x+L,57+B-h,.24,mut,(3,1.2))
    leader(x+163,57+B,x+170,78,x+175)
    tx(x+177,77,'Land',3.45,True)
    for yp in (57,66):line(x-1,yp,33,yp,.2,mut)
    line(36,51,36,72,.22,mut);tip(36,57,0,1,2.1);tip(36,66,0,-1,2.1)
    tx(33,60.2,'9.00 ±0.04',3.25,True,ink,'r')
    tx(x,45,'Dashed line locates the six nominal groove floors in projection. The ends remain open.',3.32,False,mut)
    line(250,40,250,253,.23,rule)
    label(260,248,'03    GROOVE SCHEDULE    /    SIX FULL LENGTH CUTS')
    gr(260,241,[24,44,64],[['Slot','Y centre','Width']]+[['S'+str(i+1),'%.2f ±0.05'%v,'4.00 ±0.03'] for i,v in enumerate(ys)],9.4)
    tx(260,168,'Limits apply to each finished passage. No chain dimensioning.',3.28,False,mut)
    tx(260,162,'14 mm pitch for reference. See sheet 2 for the depth check.',3.28,False,mut)
    note(260,146,'04    INSPECT BEFORE CLOSURE',[
      'Support the underside. Clean the land and the floor.',
      'Check width, centre and depth at X = 12, 90 and 168.',
      'Reference depth to the local lands on both sides.',
      'Record the slot, station and reading. Scan for local defects.',
      'Hold any reading outside 2.990 to 3.010 for review.',
      'This range assumes 0.003 reading error and 0.007 change.',
      'Confirm both bounds. A set of spot readings alone cannot',
      'establish the shape of a complete passage.'])
    note(260,81,'05    MACHINING SCOPE',[
      'Milling is proposed. Verify tool radius, burrs and end runout.',
      'The model assumes sharp corners and rectangular passages.',
      'Stock allowance, surface finish, edge breaks and the joining',
      'process require a shop trial. No toolpath is supplied.',
      'See DC01 B sheets 1 and 2 for final requirements.'])
    c.showPage()
def cover_sheet():
    title(2,'Cover and depth check    /    before drilling','Part 02    /    One aluminium cover. Use the same 180 × 100 finished envelope as the base. No holes at this stage.','Views as marked')
    label(19,248,'06    END VIEW BEFORE JOINING    /    3:1    /    COVER LIFTED FOR CLARITY')
    x,y,k=51,184,3
    rect(x,y,k*W,k*B,ink,.4,fill)
    for i,cy in enumerate(ys):
        a=x+k*cy
        rect(a-k*w/2,y+k*(B-h),k*w,k*h,ink,.35,'#ffffff')
        line(a-k*w/2+.2,y+k*B,a+k*w/2-.2,y+k*B,.8,'#ffffff')
        tx(a,y+7,'S'+str(i+1),3.12,True,teal,'c')
    rect(x,226,k*W,k*T,ink,.4,steel)
    dim(x,y,x+k*W,y,-10,'100 REF')
    dim(x,y,x,y+k*B,11,'9 NOM')
    for yp in [226,235]:line(x+k*W+1,yp,370,yp,.2,mut)
    line(366,221,366,240,.22,mut);tip(366,226,0,1,2.1);tip(366,235,0,-1,2.1)
    tx(371,229,'3.00 ±0.03',3.55,True)
    tx(x,216,'Visible gap is for illustration only. No bond thickness is modelled.',3.35,False,mut)
    tx(x+300,216,'Cover to sit flush with the base.',3.35,False,mut,'r')
    line(18,165,402,165,.23,rule)
    label(19,154,'07    LOCAL DEPTH    /    10:1    /    ALL SIX SLOTS')
    a,b=32,47
    poly=[(a,b),(a+120,b),(a+120,b+90),(a+80,b+90),(a+80,b+60),(a+40,b+60),(a+40,b+90),(a,b+90)]

    g.poly(poly,fill,True,.1)
    for p,q in zip(poly,poly[1:]+poly[:1]):line(*p,*q,.36)
    dim(a+40,b+90,a+80,b+90,8,'4 NOM')
    dim(a+120,b+60,a+120,b+90,-11,'3 NOM')
    line(a+81,b+60,a+133,b+60,.21,mut,(2,1))
    axis(a+60,b+49,a+60,b+93)
    tx(a+60,b+25,'Floor = 6.00 nominal',3.52,True,ink,'c')
    tx(a+60,b+16,'From underside to groove bottom',3.28,False,mut,'c')
    tx(a+60,b-8,'Local crop. Overall width is shown in view 06.',3.28,False,mut,'c')
    label(189,154,'08    SEPARATE THE READING FROM THE FINISHED HEIGHT')
    gr(189,147,[91,56,53],[['Control','Lower','Upper'],['Proposed reading','2.990','3.010'],['True depth with reading error','2.987','3.013'],['Finished opening after joining','2.980','3.020']],9.2)
    tx(189,103,'Worst case in mm     0.010 + 0.003 + 0.007 = 0.020 each side of 3.000.',3.65,True,teal)
    tx(189,96,'Both error bounds are trial assumptions. The finished limits on DC01 B remain unchanged.',3.3,False,mut)
    note(189,84,'09    AFTER JOINING    /    USE THE ASSEMBLY DRAWING',[
      'Inspect the contact face A, the long edge B and the end C before drilling the pair.',
      'DC01 B sheet 1 defines the eight basic locations, position, flatness and parallelism.',
      'Scan or section a trial piece to compare each passage with the original readings.',
      'Check the flow of each passage and the pressure at its ends. Record water temperature.',
      'Qualify joining, sealing and inspection separately. This supplement cannot release parts.',
      'The envelope represents finished edges. Preform allowances remain open.'])
    c.showPage()
def dxf():
    doc=ezdxf.new('R2010',setup=True,units=4)
    m=doc.modelspace()
    for layer,col in [('BASE',7),('COVER',4),('POCKETS',3),('INSPECTION',1),('NOTES',5),('DIMENSIONS',6)]:
        doc.layers.add(layer,color=col)
    def box(x,y,w,h,layer):
        m.add_lwpolyline([(x,y),(x+w,y),(x+w,y+h),(x,y+h)],close=True,dxfattribs={'layer':layer})
    def text(x,y,s):
        m.add_text(s,height=2.6,dxfattribs={'layer':'NOTES'}).set_placement((x,y),align=TextEntityAlignment.LEFT)
    for shift,layer in [(0,'BASE'),(235,'COVER')]:
        box(shift,0,L,W,layer)
        for p,u,v,angle in [((shift,114),(shift,W),(shift+L,W),0),((shift-14,0),(shift,0),(shift,W),90)]:
            m.add_linear_dim(p,u,v,angle=angle,dimstyle='EZDXF',dxfattribs={'layer':'DIMENSIONS'}).render()
        text(shift,125,'DC01 B   /   '+layer+'   /   UNDRILLED')
    for y in ys:
        box(0,y-w/2,L,w,'POCKETS')
        for x in xs:m.add_point((x,y),dxfattribs={'layer':'INSPECTION'})
    text(0,-11,'6 GROOVES   /   4 WIDE x 3 DEEP NOMINAL   /   SEE PROCESS SHEETS')
    text(0,-19,'INSPECTION POINTS ARE NOT DRILL LOCATIONS')
    text(235,-11,'COVER   /   3 NOMINAL   /   NO HOLES BEFORE JOINING')
    text(235,-19,'mm   /   DESIGN REVIEW ONLY   /   FINISHED ENVELOPE')
    doc.header['$PDMODE']=2
    doc.header['$PDSIZE']=1.5
    path=HERE/'Undrilled.dxf'
    doc.saveas(path)
    check=ezdxf.readfile(path)
    assert check.units==4 and not check.audit().has_errors
    m=check.modelspace()
    assert not len(m.query('CIRCLE')) and len(m.query('LWPOLYLINE'))==8
    np.testing.assert_allclose(sorted(o.get_measurement() for o in m.query('DIMENSION')),[100,100,180,180])
    targets=[(0.,0.,180.,100.),(235.,0.,415.,100.)]+[(0.,t-2,180.,t+2) for t in channels]
    for entity,target in zip(m.query('LWPOLYLINE'),targets):
        xy=np.asarray(entity.get_points('xy'))
        assert entity.closed
        np.testing.assert_allclose([*xy.min(axis=0),*xy.max(axis=0)],target)
    np.testing.assert_allclose([tuple(p.dxf.location)[:2] for p in m.query('POINT')],[(x,y) for y in channels for x in xs])
    with (HERE/'station_plan.csv').open('w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow('slot x_from_end_mm y_from_long_edge_mm min_reading_mm max_reading_mm'.split())
        for i,y in enumerate(channels):
            for x in xs:writer.writerow(['S'+str(i+1),x,y,format(h-r/1000,'.3f'),format(h+r/1000,'.3f')])
    print('DXF reopened. 8 contours, 4 dimensions and 18 inspection points checked.')
if __name__=='__main__':
    c=g.c=Canvas(str(HERE/'ProcessSheets.pdf'),invariant=1,pageCompression=1)
    c.setTitle('DC01 B | Process review P1');c.setAuthor('Zaib Un Nisa')
    base_sheet();cover_sheet();c.save()
    dxf()
    import fitz
    from PIL import Image
    with fitz.open(HERE/'ProcessSheets.pdf') as pdf:
        # 246 by 135.3 mm crop in the top view, with the labels and all 18 stations.
        image=pdf[0].get_pixmap(clip=fitz.Rect(8.5*mm,56*mm,254.5*mm,191.3*mm),matrix=fitz.Matrix(3,3))
        Image.frombytes('RGB',(image.width,image.height),image.samples).resize((1600,880),Image.Resampling.LANCZOS).save(HERE/'stations.png')
