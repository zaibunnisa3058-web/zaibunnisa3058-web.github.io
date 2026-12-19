"""A3 design review drawings for DC01 and WR01. All drawing coordinates in paper mm.
Use this file in the folder containing rack and ring, after running the two geometry scripts.
"""
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from matplotlib.font_manager import findfont,FontProperties
import math,sys
for alias,bold in [('r',False),('b',True)]:
    pdfmetrics.registerFont(TTFont(alias,findfont(FontProperties(family='DejaVu Sans',weight='bold' if bold else 'normal'))))
ink='#102a3c';mut='#355264';teal='#006b6c';rule='#a4b6c1';fill='#e8eff3';steel='#c4d5df';bronze='#efd0a2';white='#ffffff'
def rect(x,y,w,h,color=ink,lw=.3,f=None):
    c.setLineWidth(lw);c.setStrokeColor(HexColor(color))
    if f:c.setFillColor(HexColor(f))
    c.rect(x,y,w,h,fill=int(bool(f)))
def line(x,y,u,v,width=.25,col=ink,dash=()):
    c.setLineWidth(width);c.setStrokeColor(HexColor(col));c.setDash(dash);c.line(x,y,u,v);c.setDash([])
def circ(x,y,r,col=ink,wt=.35,f=None):
    c.setLineWidth(wt);c.setStrokeColor(HexColor(col))
    if f:c.setFillColor(HexColor(f))
    c.circle(x,y,r,fill=int(bool(f)))
def tx(x,y,s,z=3.1,b=False,col=ink,align='l',limit=None,angle=0):
    font='b' if b else 'r'
    if limit:
        length=pdfmetrics.stringWidth(s,font,z)
        if length>limit:print('text width warning',s,length,limit)
    c.saveState();c.translate(x,y);c.rotate(angle);c.setFillColor(HexColor(col));c.setFont(font,z)
    {'l':c.drawString,'c':c.drawCentredString,'r':c.drawRightString}[align](0,0,s);c.restoreState()
def poly(pts,col=ink,fill=True,wt=.3):
    p=c.beginPath();p.moveTo(*pts[0])
    for pt in pts[1:]:p.lineTo(*pt)
    p.close();c.setLineWidth(wt);c.setStrokeColor(HexColor(col));c.setFillColor(HexColor(col));c.drawPath(p,fill=int(fill))
def tip(x,y,dx,dy,sz=2.8,wide=.46,col=mut):
    norm=math.hypot(dx,dy);a=dx/norm;b=dy/norm
    poly([(x,y),(x-sz*a+wide*b,y-sz*b-wide*a),(x-sz*a-wide*b,y-sz*b+wide*a)],col,True,.13)
def dim(x1,y1,x2,y2,offset,label,boxed=False):
    # Offset is positive left of the directed dimension line.
    length=math.hypot(x2-x1,y2-y1)
    c.saveState();c.translate(x1,y1);c.rotate(math.degrees(math.atan2(y2-y1,x2-x1)))
    sign=1 if offset>0 else -1
    for x in (0,length):line(x,sign*1.3,x,offset+sign*2,.18,mut)
    line(0,offset,length,offset,.22,mut)
    for x,d in [(0,-1),(length,1)]:tip(x,offset,d,0,2.5 if length>12 else 1.85)
    width=pdfmetrics.stringWidth(label,'r',3.35)+3.2
    if boxed:rect((length-width)/2,offset+1.2,width,5.9,mut,.22,white)
    tx(length/2,offset+(2.9 if boxed else 1.45),label,3.35,False,mut,'c');c.restoreState()
def axis(x,y,u,v):line(x,y,u,v,.17,mut,(5,1,1,1))
def cross(x,y,r):
    axis(x-r,y,x+r,y);axis(x,y-r,x,y+r)
def leader(x,y,ax,ay,bx):
    line(x,y,ax,ay,.25);line(ax,ay,bx,ay,.25);tip(x,y,x-ax,y-ay,2.9,.45,ink)
def datum(x,y,key,dx=0,dy=-1):
    poly([(x-2*dy,y+2*dx),(x+2*dy,y-2*dx),(x+3.2*dx,y+3.2*dy)])
    line(x,y,x+dx*8.5,y+dy*8.5)
    rect(x+dx*12-3.5,y+dy*12-3.5,7,7,ink,.33,white)
    tx(x+dx*12,y+dy*12-1.35,key,3.8,True,ink,'c')
def fcf(x,y,kind,value,refs=''):
    """Boxed feature controls. x,y is the midpoint of the left edge."""
    a=x+4.6
    rect(x,y-4,9.2,8,ink,.32,white)
    if kind=='pos':
        circ(a,y,2.15);line(a-3.2,y,a+3.2,y,.35);line(a,y-3.2,a,y+3.2,.35)
    if kind=='flat':poly([(a-3.1,y-1.6),(a+1.5,y-1.6),(a+3.1,y+1.6),(a-1.5,y+1.6)],ink,False,.38)
    if kind=='par':
        for j in [-1,1]:line(a-1.4+j,y-2.4,a+1.4+j,y+2.4,.43)
    if kind=='perp':
        line(a-2.8,y-2,a+2.8,y-2,.42);line(a,y-2,a,y+2.5,.42)
    if kind=='cyl':
        circ(a,y,1.7,wt=.33)
        for j in [-1,1]:line(a+j*1.95-1.1,y-2.55,a+j*1.95+1.1,y+2.55,.35)
    if kind=='run':
        line(a-2,y-2.4,a+2,y+2.4,.4);tip(a+2,y+2.4,4,4.8,2.4,.5,ink)
    rect(x+9.2,y-4,19,8,ink,.32,white);tx(x+18.7,y-1.24,value,3.55,False,ink,'c')
    for j,ref in enumerate(refs):
        rect(x+28.2+8*j,y-4,8,8,ink,.32,white);tx(x+32.2+8*j,y-1.24,ref,3.6,True,ink,'c')
def head(code,title,page,subtitle,scale):
    c.setPageSize((420*mm,297*mm));c.scale(mm,mm)
    rect(8,8,404,281,ink,.45)
    line(8,264,412,264,.38);line(8,32,412,32,.45)
    tx(16,278,title,6.35,True);tx(16,269,subtitle,3.48,False,mut)
    tx(403,278,code+'    /    B',5.4,True,teal,'r');tx(403,269,'DESIGN REVIEW     •     SHEET '+str(page)+' OF 2',3.35,True,ink,'r')
    for x in [116,204,297,368]:line(x,8,x,32,.3)
    for x,k,v in [(15,'PORTFOLIO','Zaib Un Nisa, PhD'),(122,'REFERENCE','20 °C   /   dimensions in mm'),(210,'DRAWING SCALE',scale),(303,'STATUS','Concept for review'),(373,'REVISION','B   /   2026')]:
        tx(x,23.3,k,2.8,True,teal);tx(x,14.8,v,3.6,True)
def label(x,y,s):
    tx(x,y,s,3.65,True,teal)
def note(x,y,heading,lines):
    label(x,y,heading)
    for j,s in enumerate(lines):tx(x,y-7-5.6*j,s,3.32,False,mut)
def gr(x,y,widths,rows,height=9,boxed=()):
    for i,row in enumerate(rows):
        xx=x
        for j,(w,s) in enumerate(zip(widths,row)):
            yy=y-(i+1)*height
            rect(xx,yy,w,height,rule,.17,fill if i==0 else white)
            if i and j in boxed:rect(xx+w/2-6.8,yy+height/2-2.9,13.6,5.8,ink,.23)
            tx(xx+w/2,yy+height/2-1.12,s,3.15,i==0,ink,'c',w-2)
            xx+=w
def dc():
    head('DC01','Server cold plate   /   mounting pattern',1,'Plan view of the joined pair. Hidden lines locate the six coolant passages. See sheet 2 for machining dimensions.','1:1 at A3   /   do not scale')
    label(20,247,'01    FINISHED ASSEMBLY')
    x,y=48,104
    rect(x,y,180,100,ink,.48)
    for j in range(6):
        for edge in [-2,2]:line(x,y+15+j*14+edge,x+180,y+15+j*14+edge,.25,mut,(3,1.2))
    for j,b in enumerate([5,95]):
        for i,a in enumerate([12,64,116,168]):
            circ(x+a,y+b,2.5)
            cross(x+a,y+b,4.2)
            tx(x+a+5.2,y+b-1.0,'H'+str(4*j+i+1),2.75,True,teal)
    dim(x,y+100,x+180,y+100,27,'180.00 ±0.10')
    dim(x,y,x,y+100,18,'100.00 ±0.10')
    datum(119,y,'B');datum(x,151,'C',-1,0)
    # Position control attached to the hole size callout.
    leader(216+1.768,199+1.768,234,217,245)
    tx(246,219,'8X Ø5.00 +0.10 / 0  THRU',3.4,True)
    fcf(245,211,'pos','Ø0.16','ABC')
    tx(247,201,'RFS    /    joined pair',3.05,False,mut)
    label(312,246,'02    BASIC HOLE COORDINATES')
    tx(312,237,'X from C. Y from B. Boxed values are basic.',3.13)
    gr(312,231,[23,30,30],[('Hole','X','Y')]+[('H'+str(i+1),str([12,64,116,168][i%4]),str(5 if i<4 else 95)) for i in range(8)],10,(1,2))
    note(312,127,'REFERENCE FRAME',['A    Lower contact plane, sheet 2.','B    Long side at Y = 0.','C    End face at X = 0.','Use this frame for the mating fixture.'])
    label(20,81,'03    LONG EDGE VIEW   /   FACE B')
    rect(48,52,180,12,ink,.45);line(48,61,228,61)
    for x0 in [12,64,116,168]:
        for j in [-2.5,2.5]:line(48+x0+j,52,48+x0+j,64,.21,mut,(2,.9))
        axis(48+x0,50,48+x0,66)
    datum(125,52,'A')
    dim(228,52,228,64,-17,'12 REF')
    leader(76,52,62,42,42);fcf(14,42,'flat','0.05')
    leader(184,64,202,79,217);fcf(217,79,'par','0.05','A')
    note(267,85,'PROCESS AND INSPECTION',['Mill the slots before joining the cover. Drill the finished pair together.','Inspect the complete hole axes relative to A, B and C. No size bonus.','The lower face must lie between two parallel planes 0.05 apart.','The upper face must lie in a 0.05 zone parallel to A.','Check all eight axes and mating features before assembly.','GD&T notation follows ASME Y14.5 conventions.'])
    c.showPage()
    head('DC01','Server cold plate   /   channel section',2,'End view looking along the passages. Slot limits apply to the finished water path. The cover and base share a nominal 100 mm width.','3:1 at A3   /   do not scale')
    label(21,247,'04    END SECTION   /   WIDTH FROM B')
    x,y=55,173
    for j in range(6):
        X=x+3*(15+j*14)
        rect(X-6,y+18,12,9,ink,.28,'#dff3f3')
    path=[(x,y),(x+300,y),(x+300,y+27)]
    for j in reversed(range(6)):
        X=x+3*(15+j*14)
        path.extend([(X+6,y+27),(X+6,y+18),(X-6,y+18),(X-6,y+27)])
    path.append((x,y+27));poly(path,ink,False,.47)
    rect(x,y+27,300,9,ink,.45,steel)
    for j in range(6):
        X=x+3*(15+j*14)
        axis(X,y+15,X,y+43)
        tx(X,y+48,'S'+str(j+1),3,True,teal,'c')
    dim(x,y,x+300,y,-19,'100 REF')
    dim(x,y,x,y+27,16,'9.00 ±0.04')
    dim(x+300,y+27,x+300,y+36,-16,'')
    tx(376,203.5,'3.00 ±0.03',3.35,True)
    datum(x,y+15,'B',-1,0)
    datum(170,y,'A')
    leader(135.9,196,125,232,107);tx(104,231,'6X  4.00 ±0.03 wide',3.33,True,ink,'r')
    leader(268,191,286,232,301);tx(303,231,'6X  3.00 ±0.02 deep',3.33,True)
    label(20,136,'05    SLOT CENTRES')
    gr(20,129,[23,36,31],[('Slot','Y from B','Limit')]+[('S'+str(k+1),f'{15+14*k}.00','±0.05') for k in range(6)],10)
    tx(20,50,'Centres are individually dimensioned.',3.12)
    tx(20,44,'The 14 mm pitch is for reference only.',3.12)
    note(124,136,'06    GEOMETRIC LIMITS',['Minimum floor thickness at the slot bottom','8.96 − 3.02 = 5.94 mm.','Minimum rib between adjacent slots','14.00 − 2 × 0.05 − 4.03 = 9.87 mm.','See sheet 1 for finished length and width.','Edges finish flush at the common datums.'])
    note(124,83,'07    DESIGN SCOPE',['Aluminium base and lid, one of each.','Bond thickness is idealized as zero.','Headers and fittings are external.','Joining process and leak testing remain open.','No pressure rating is assigned.'])
    note(261,136,'08    FIXTURE CHECK',['Assumed mating stud diameter   4.52 mm maximum.','Stud axis position zone   Ø0.14 at the mating plane.','Hole axis position zone   Ø0.16 through the plate.','Minimum radial allowance for ideal parallel axes','(5.00 − 4.52) / 2 − (0.16 + 0.14) / 2 = 0.09 mm.'])
    note(261,89,'09    CHECK THE FINISHED PART',['Inspect groove width, depth and location before closure.','Recheck A flatness and the top face after joining.','Verify open passage dimensions and flow after closure.','Monitor pressure at each channel, not just the supply.','Numerical limits are proposed targets for review.'])
    c.showPage()
def ring():
    head('WR01','Pump wear ring   /   free part limits',1,'Separate components before fitting. Dimensions apply before fitting. Datum A is the axis of the ring outside diameter.','1:1 at A3   /   do not scale')
    for x,Ro,Ri,L,title in [(68,25.02375,20.00375,30,'01   BRONZE RING'),(200,40,25.00375,30,'02   STEEL HOUSING'),(334,19.9175,0,60,'03   STEEL ROTOR LAND')]:
        tx(x,249,title,3.7,True,teal,'c')
        circ(x,196,Ro,ink,.46,bronze if x==68 else fill)
        if Ri:circ(x,196,Ri,ink,.42,white)
        cross(x,196,Ro+4)
        z=115-L/2
        if Ri:
            for lo in [x-Ro,x+Ri]:rect(lo,z,Ro-Ri,L,ink,.38,bronze if x==68 else fill)
        else:rect(x-Ro,z,Ro*2,L,ink,.4,fill)
        axis(x,z-4,x,z+L+4)
        dim(x+Ro,z,x+Ro,z+L,-12,'30.00 ±0.05' if Ri else '60.00 ±0.10')
        dim(x-Ro,z,x+Ro,z,-14, {68:'Ø50.040 to 50.055',200:'Ø80.00 ±0.10',334:'Ø39.830 to 39.840'}[x])
        if Ri:dim(x-Ri,z+L,x+Ri,z+L,11,'Ø40.000 to 40.015' if x==68 else 'Ø50.000 to 50.015')
    # Datum feature symbol in line with the outside diameter dimension.
    line(93.02375,86,96,86)
    datum(93.02375,86,'A',1,0)
    leader(48,110,37,126,30);fcf(13,135,'run','0.010','A');line(30,126,30,131)
    leader(43,103,29,94,24);line(24,94,24,83);fcf(12,79,'cyl','0.006')
    leader(175,107,150,91,139);fcf(123,83,'cyl','0.008');line(139,91,139,87)
    leader(314.08,101,295,90,285);fcf(271,82,'cyl','0.006');line(285,90,285,86)
    line(15,65,405,65,.24,rule)
    note(17,57,'RING',['Bore circular runout at each section relative to A.','Control cylindricity of the free outside diameter.'])
    note(151,57,'HOUSING',['Measure the seat before pressing. Check the full bore.','Keep the ring and housing end faces aligned.'])
    note(284,57,'ROTOR',['Measure the running land over its full length.','Verify installed axis offset separately.'])
    c.showPage()
    head('WR01','Pump wear ring   /   fitted section',2,'Reference geometry at the midpoints of the B limits, 20 °C. Colours identify parts. The fitted gap is too small to resolve at drawing scale.','2:1 at A3   /   do not scale')
    label(20,247,'04    ASSEMBLY SECTION')
    x,y=117,164
    ro=80.00802640956847;interface=50.017602254478774;ri=39.97597579995109
    for inner,outer,col in [(interface,ro,steel),(ri,interface,bronze)]:
        for lo in [x-outer,x+inner]:rect(lo,y-30,outer-inner,60,ink,.3,col)
    rect(x-39.835,y-60,79.67,120,ink,.3,'#eff3f5')
    axis(x,y-70,x,y+70)
    tx(117,160,'ROTOR',4,True,mut,'c')
    dim(x+ro,y-30,x+ro,y+30,-13,'30 REF')
    leader(x-45,y+21,61,214,32);tx(32,218,'Ring',3.4,True)
    leader(x+65,y+23,189,214,205);tx(186,218,'Housing',3.4,True)
    gr(236,247,[80,78],[('At nominal fit','Calculated at 20 °C'),('Free diametral interference','0.0400 mm'),('Contact pressure','15.644 MPa'),('Fitted bore','Ø39.97598 mm'),('Fitted interface','Ø50.01760 mm'),('Concentric radial gap','70.49 µm'),('Gap at 20 µm eccentricity','50.49 µm')],10.5)
    note(237,160,'05    MEASUREMENT SEQUENCE',['1.  Record free diameters and ambient temperature.','2.  Check cylinder form and bore runout before installation.','3.  Measure the fitted bore at several angles and depths.','4.  Check the installed offset against the 20 µm assumption.','5.  Verify the minimum local gap directly, including form error.','6.  Compare axial leakage at a controlled pressure difference.'])
    line(15,90,405,90,.23,rule)
    note(19,80,'06    ASSEMBLY TARGETS',['Check local gap ≥ 30 µm for both temperature cases.','Screen leakage ≤ 0.35 L/min at 20 kPa with a stationary rotor.','The calculation uses a 30 mm nominal axial overlap.','Offsets, form error and wear require direct inspection.'])
    note(220,80,'07    LIMITS OF THE STUDY',['GD&T notation uses ASME Y14.5 conventions. Dimensions are proposed.','Material properties are illustrative. No alloy or process is qualified.','The elastic model omits yielding, end effects and installation loads.','No speed, pressure, service life or safety rating is assigned.'])
    c.showPage()
if __name__=='__main__':
    for folder,fn in [('rack',dc),('ring',ring)]:
        if len(sys.argv)>1 and folder not in sys.argv[1:]:continue
        c=Canvas(str(Path(folder,'drawing.pdf')),invariant=1,pageCompression=1)
        c.setAuthor('Zaib Un Nisa');c.setTitle('Design review | '+('DC01' if folder=='rack' else 'WR01'))
        fn();c.save()
