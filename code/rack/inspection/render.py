"""Render the DC01 B plan and alignment sweep from the checked CSVs.
All sweeps are independent dimensional cases. The MP4 clock has no physical meaning.
"""
from pathlib import Path
from functools import lru_cache
import subprocess,sys
from PIL import Image,ImageDraw,ImageFont
from matplotlib.font_manager import FontProperties,findfont
from fit import root,rows,HOLE_ZONE
sys.path.insert(0,str(root.parent))
from design import channels
holes=rows(root/'axes.csv')
cases=rows(root/'alignment.csv')
assert len(cases)==121 and int(cases[90]['offset_um'])==90
cad=rows(root/'geometry_checks.csv')[0]
ink,sea,blue,red,dim,grid='#112e45','#006e6b','#245da8','#b43e21','#435f70','#cadce1'
bg='#fbfdfe'
scale=2
@lru_cache(None)
def font(size,bold):
    return ImageFont.truetype(findfont(FontProperties(family='DejaVu Sans',weight='bold' if bold else 'normal')),size*scale)
def xy(v):return tuple(round(k*scale) for k in v)
def txt(x,y,s,size=22,c=ink,b=False,a='lm'):
    ft=font(size,b)
    box=d.textbbox(xy((x,y)),s,font=ft,anchor=a)
    assert 0<=box[0] and box[2]<im.width and 0<=box[1] and box[3]<im.height,(s,box)
    d.text(xy((x,y)),s,font=ft,anchor=a,fill=c)
def line(x,y,x2,y2,c=grid,t=1):
    d.line(xy((x,y,x2,y2)),fill=c,width=round(scale*t))
def rect(x,y,X,Y,c,edge=None,t=1):
    d.rectangle(xy((x,y,X,Y)),fill=c,outline=edge,width=round(t*scale))
def circle(x,y,r,fill,edge=None,t=1):
    d.ellipse(xy((x-r,y-r,x+r,y+r)),fill=fill,outline=edge,width=round(t*scale))
def start(w=1280,h=720):
    global im,d
    im=Image.new('RGB',(w*scale,h*scale),bg)
    d=ImageDraw.Draw(im)
def banner(title,label):
    start()
    txt(52,46,'DC01   /   REVISION B',18,sea,True)
    txt(1228,46,label,18,dim,True,'rm')
    txt(52,105,title,36,ink,True)
    line(52,151,1228,151)
def plan(x,y,s):
    W,L=[float(cad[k]) for k in ['width_mm','length_mm']]
    rect(x,y,x+L*s,y+W*s,'#d7edf0',sea,2)
    for u in channels:
        a=y+s*(W-u)
        h=s*float(cad['groove_width_mm'])/2
        rect(x,a-h,x+L*s,a+h,'#92c8cf','#548f99')
    for r in holes:
        a=x+s*float(r['X_mm'])
        b=y+s*(W-float(r['Y_mm']))
        circle(a,b,s*float(cad['bore_mm'])/2,'white',ink,1.7)
        if int(r['hole'])==6:
            circle(a,b,4*s,None,red,3)
            line(a,b-4*s,a,b-10*s,red,2)
            txt(a,b-14*s,'H6',21,red,True,'mm')
def first():
    banner('The stud fits. The hole is out of position.','SIMULATED INSPECTION   /   PLAN VIEW')
    plan(61,248,3.24)
    txt(60,607,'180 × 100 mm    /    Hole centres at basic locations',20,dim)
    txt(60,654,'H6 is 64 mm from C and 95 mm from B.',22,ink,True)
    line(690,205,690,659)
    txt(966,209,'H6 centre offset (µm)',23,ink,True,'mm')
    x,y,k=961,390,1.57
    circle(x,y,k*HOLE_ZONE/2,'#dcf3ef',sea,2.2)
    line(x-163,y,x+163,y,dim)
    line(x,y-149,x,y+149,dim)
    txt(x+168,y,'X',18,dim,True)
    txt(x+9,y-142,'Y',18,dim,True)
    tx,ty=float(holes[5]['dx_um']),float(holes[5]['dy_um'])
    line(x,y,x+tx*k,y-ty*k,red,2)
    circle(x,y,4,ink)
    circle(x+tx*k,y-ty*k,6,red)
    txt(x+tx*k+15,y-ty*k+12,'(+60, −60)',18,red,True)
    txt(966,565,'Position zone   Ø160 µm',21,sea,True,'mm')
    txt(966,605,'Position error   Ø%.2f µm'%float(holes[5]['error_diameter_um']),21,red,True,'mm')
    txt(966,648,'Ideal straight axis, normal to A',18,dim,False,'mm')
    return im
def plot(j):
    r=cases[j]
    offset=int(r['offset_um'])
    g,g6=[float(r[k]) for k in ('drawing_min_um','sample_min_um')]
    banner('How much room is left around the stud?','STATIC SWEEP   /   PARALLEL AXES')
    txt(93,196,'Minimum radial clearance (µm)',22,ink,True)
    X=lambda u: 102+u*5.6
    Y=lambda v: 222+(120-v)*2.18
    rect(X(0),Y(0),X(120),Y(-40),'#fbece6')
    for v in range(-40,121,20):
        line(X(0),Y(v),X(120),Y(v),dim if v==0 else grid,1.6 if v==0 else 1)
        txt(85,Y(v),str(v).replace('-','−'),18,dim,False,'rm')
    for v in range(0,121,20):
        txt(X(v),Y(-40)+25,str(v),18,dim,False,'mm')
    txt(435,642,'Fixture offset bound (µm)',21,ink,False,'mm')
    txt(120,Y(-19),'Possible interference',17,red)
    for key,col in [('sample_min_um',blue),('drawing_min_um',sea)]:
        path=[xy((X(float(t['offset_um'])),Y(float(t[key])))) for t in cases]
        d.line(path,fill=col,width=4*scale)
    line(X(offset),Y(120),X(offset),Y(-40),ink,1.5)
    for v,col in ((g6,blue),(g,sea)):
        circle(X(offset),Y(v),8,col,'white',2)
    line(819,190,819,650)
    txt(855,209,'Fixture offset bound',20,dim)
    txt(855,257,f'{offset} µm',33,ink,True)
    txt(855,330,'Drawing limits',21,sea,True)
    txt(855,375,('%.0f µm'%g).replace('-','−'),30,sea if g>=0 else red,True)
    txt(855,445,'Simulated plate at H6',21,blue,True)
    txt(855,490,('%.2f µm'%g6).replace('-','−'),30,blue if g6>=0 else red,True)
    line(855,536,1225,536)
    txt(855,583,'H6 position still exceeds',21,red,True)
    txt(855,616,'the drawing limit.',21,red,True)
    return im
def thumbnail():
    start(800,422)
    plan(39,88,2.52)
    line(515,52,515,370)
    x,y=651,207
    circle(x,y,99,'#dcf3ef',sea,3)
    line(x-121,y,x+121,y,dim)
    line(x,y-121,x,y+121,dim)
    h6=holes[5]
    a=x+99*float(h6['dx_um'])/(HOLE_ZONE/2)
    b=y-99*float(h6['dy_um'])/(HOLE_ZONE/2)
    line(x,y,a,b,red,3)
    circle(a,b,6,red)
    txt(x,355,'H6',23,red,True,'mm')
    im.resize((800,422),Image.Resampling.LANCZOS).save(root/'thumb.webp',quality=96)
def movie():
    thumbnail()
    first().save(root/'location.png')
    plot(80).save(root/'clearance.png')
    first().resize((1280,720),Image.Resampling.LANCZOS).save(root/'poster.webp',quality=95)
    start(1200,630)
    txt(65,72,'Zaib Numerics     /     DC01',25,sea,True)
    txt(65,193,'Does the plate fit',42,ink,True)
    txt(65,250,'and pass inspection?',42,ink,True)
    txt(65,347,'Eight mounting holes',25,dim)
    txt(65,394,'One position error',25,dim)
    plan(630,185,2.75)
    txt(65,562,'Zaib Un Nisa, PhD',23,ink,True)
    im.resize((1200,630),Image.Resampling.LANCZOS).save(root/'share.jpg',quality=95)
    timeline=[-1]*72+list(range(81))+[80]*36+list(range(81,101))+[100]*45+list(range(101,121))+[120]*30
    assert [timeline[k] for k in (30,168,225)]==[-1,80,100]
    cmd=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','15',
         '-i','-','-an','-vcodec','libx264','-crf','18','-threads','3','-pix_fmt','yuv420p','-movflags','+faststart',str(root/'fit.mp4')]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    old=None
    for v in timeline:
        if v!=old:
            frame=first() if v==-1 else plot(v)
            buf=frame.resize((1280,720),Image.Resampling.LANCZOS).tobytes()
        proc.stdin.write(buf)
        old=v
    proc.stdin.close()
    assert proc.wait()==0
    print(len(timeline),'frames at 15 fps')
if __name__=='__main__':movie()
