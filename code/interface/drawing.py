"""TI01. Two A3 review sheets. Sizes in mm. Run from this directory."""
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
def sheet1():
    head('TI01','Thermal pad fixture   /   mounting bed',1,'Item 1. The upper seating surface establishes datum A. Boxed hole coordinates are basic. The holes fasten the bed to the test stand.','2:1 at A3   /   do not scale')
    label(19,249,'01    MOUNTING PATTERN')
    rect(40,96,248,128,ink,.44)
    for j,y in enumerate([116,204]):
        for i,x in enumerate([52,276]):
            circ(x,y,5.2);cross(x,y,8)
            tx(x+(9 if i==0 else -9),y-1,'H'+str(1+2*j+i),3.1,True,teal,'l' if i==0 else 'r')
    dim(40,224,288,224,13,'124.00 ±0.10')
    dim(40,96,40,224,21,'64.00 ±0.10')
    datum(40,146,'C',-1,0);datum(155,96,'B')
    leader(55.677,207.677,75,215,88)
    tx(90,216,'4X  Ø5.20 +0.10 / 0   THRU',3.4,True)
    # Custom position frame with circled M for maximum material condition.
    fcf(90,208,'pos','','')
    rect(99.2,204,23.5,8,ink,.32,white);tx(100.8,206.8,'Ø0.20',3.4)
    circ(118.4,208,2.7,ink,.28);tx(118.4,206.85,'M',3.1,True,ink,'c')
    for i,key in enumerate('ABC'):
        rect(122.7+i*8,204,8,8,ink,.32,white);tx(126.7+i*8,206.8,key,3.4,True,ink,'c')
    label(18,78,'02    ELEVATION SEEN FROM B')
    rect(40,49,248,12,ink,.42)
    for x in (52,276):
        for v in (-5.2,5.2):line(x+v,49,x+v,61,.2,mut,(2,1))
        axis(x,47,x,63)
    datum(120,61,'A',0,1)
    leader(158,61,176,72,188);fcf(188,72,'flat','0.010')
    dim(288,49,288,61,-10,'')
    tx(302,53.8,'6.00 ±0.05',3.25)
    label(309,247,'03    BASIC COORDINATES')
    tx(309,239,'X from C. Y from B. All four axes normal to A.',3.2)
    gr(309,232,[25,32,32],[('Hole','X','Y'),('H1','6','10'),('H2','118','10'),('H3','6','54'),('H4','118','54')],11,(1,2))
    note(309,164,'04    POSITION AT MMC',['At Ø5.20, the allowed position zone is Ø0.20.','Each increase in size adds equal position','tolerance for an ideal cylindrical hole.','Virtual condition   Ø5.20 − 0.20 = Ø5.00.','Use the basic pattern for the fixed pins.'])
    note(309,113,'05    CHECK BEFORE ASSEMBLY',['Inspect hole size, form and the full axes.','Seat A first, then locate against B and C.','Use the Ø5.00 virtual boundary to check fit.','Gauge tolerances require a separate design.','Check A with the bed free of clamp load.'])
    tx(40,38,'Material concept    /    Aluminium plate. Remove burrs at the seating face. Datum B is the long face nearest H1 and H2.',3.18,False,mut)
    c.showPage()
def sheet2():
    head('TI01','Thermal pad fixture   /   assembled stack',2,'External press shoes seat the cooling lid on two matched stops. The 36 × 36 mm active square is centred under the pad. Clamp tooling is outside this model.','Views as marked')
    label(19,249,'06    STACK ACROSS THE HEATER CENTRE     /     2:1')
    x,y=35,184
    rect(x,y,248,12,ink,.42,steel)
    for s in (59,231):rect(s,196,28,13.6,ink,.4,fill)
    rect(119,196,80,12,ink,.37,bronze)
    rect(121,208,76,1.6,ink,.28,'#4dbeae')
    rect(59,209.6,200,12,ink,.4,'#9ad4dc')
    leader(63,203,46,231,29);tx(29,234,'2   Left stop',3.26,True)
    leader(253,203,270,231,282);tx(282,234,'3   Right stop',3.26,True,ink,'r')
    tx(159,214.4,'6    Cooling lid',3.35,True,ink,'c')
    tx(159,200.8,'4    Heater',3.32,True,ink,'c')
    tx(159,188.6,'1    Mounting bed',3.28,True,ink,'c')
    leader(196,208.8,210,174,218);tx(220,172.8,'5   Pad   /   0.80 REF',3.3,True)
    dim(35,184,35,196+13.6+12,13,'18.80 REF')
    label(295,249,'07    FREE SIZES    /    ITEMS 2 TO 6')
    gr(295,241,[17,52,38],[('Item','Plan dimensions','Thickness'),('2, 3','14.00 × 64.00','6.80 ±0.02'),('4','40.00 × 40.00','6.000 ±0.025'),('5','38.00 × 38.00','1.00 ±0.04'),('6','100.00 × 64.00','6.00 ±0.05')],10.3)
    tx(295,182,'Plan sizes on this sheet   ±0.10 per dimension.',3.1)
    tx(295,175,'Heights apply to free parts before pressing.',3.1)
    line(18,163,402,163,.2,rule)
    label(18,151,'08    BOTH STOPS    /    4:1')
    rect(45,94,56,27.2,ink,.4,fill)
    datum(69,94,'D')
    leader(92,94,105,80,111);fcf(111,80,'flat','0.005')
    leader(83,121.2,99,136,104);fcf(104,136,'par','0.005','D')
    dim(45,94,45,121.2,13,'6.80 REF')
    tx(73,106,'Steel',3.55,True,ink,'c')
    for j,s in enumerate(['Match the two heights within 0.005 mm.','D is the lower face of each individual stop.','Measure both ends and the centre.']):tx(19,63-j*6,s,3.28,False,mut)
    note(155,151,'09    LOCATION ON THE BED',['Set the left edges at X = 12 and 98 from C.','Align the lid left edge at X = 12 from C.','Align the stops and lid to B at Y = 0.','Centre items 4 and 5 at X = 62, Y = 32.','Assembly location allowance   ±0.20 per axis.','Check full coverage of the active square.'])
    note(155,99,'10    MATERIAL ASSUMPTIONS',['2 and 3    Matched steel stops','4    Copper heater block','5    Compliant thermal pad','6    Aluminium cooling lid','Measure pad thickness under a defined load.'])
    note(291,151,'11    ASSEMBLED GAP',['Gap = stop height − heater height + seating error.','Proposed combined seating error   ±0.015.','Measure the gap across the loaded area.','Required local gap   0.74 to 0.86 mm.','Check with the lid on both stops.','The form controls alone cannot guarantee this gap.'])
    note(291,99,'12    REVIEW LIMITS',['Target pad compression   10% to 30%.','Heater surface screen   55 °C at 60 W.','Confirm load, contact resistance and pad creep.','No clamp force or pad grade is specified.','GD&T uses ASME Y14.5 conventions for review.'])
    c.showPage()
if __name__=='__main__':
    c=Canvas('drawing.pdf',invariant=1,pageCompression=1)
    c.setAuthor('Zaib Un Nisa');c.setTitle('TI01 | Thermal interface fixture')
    sheet1();sheet2();c.save()
