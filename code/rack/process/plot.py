"""P1. All video frames are independent tolerance cases, not elapsed physical time."""
import csv,subprocess
from pathlib import Path
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
from matplotlib.font_manager import FontProperties,findfont
root=Path(__file__).resolve().parent
def rows(file):
    with (root/file).open() as f:return list(csv.DictReader(f))
data=rows('readings.csv')
cad=rows('solids.csv')[0]
assert [int(i['reading_half_um']) for i in data]==list(range(26))
assert [int(i['height_half_um']) for i in data]==list(range(10,36))
E=int(data[0]['error_um'])
J=int(data[0]['joining_um'])
R=max(int(i['reading_half_um']) for i in data if int(i['depth_ok']))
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
def section(x0,y0,k):
    W,B,T=(float(cad[key]) for key in ('width_mm','base_mm','cover_mm'))
    rect(x0,y0,x0+W*k,y0+B*k,'#c7dbe4',ink,1.6)
    for j in map(str,range(1,7)):
        a=x0+float(cad['centre'+j+'_mm'])*k
        w=float(cad['width'+j+'_mm'])*k
        h=float(cad['depth'+j+'_mm'])*k
        rect(a-w/2,y0,a+w/2,y0+h,'#f9fcfd',ink,1.45)
        line(a-w/2+1.6,y0,a+w/2-1.6,y0,bg,3)
        txt(a,y0+B*k+25,'S'+j,18,dim,True,'mm')
    rect(x0,y0-T*k-25,x0+W*k,y0-25,'#83c6c3',sea,1.55)
def open_view():
    banner('Checking groove depth before joining the cover','NOMINAL SECTION   /   mm')
    section(58,320,7.05)
    txt(58,201,'Cover lifted to expose the six passages',24,ink,True)
    txt(58,485,'Each groove is 4 mm wide and 3 mm deep.',23,dim)
    txt(58,533,'The drawing controls the finished opening.',23,ink,True)
    txt(58,597,'Finished height',21,dim)
    txt(58,648,'2.980 to 3.020 mm',30,sea,True)
    line(805,202,805,659)
    txt(846,207,'One side of the tolerance',22,ink,True)
    y=277
    for v,name,col in [(E,'Reading error',blue),(J,'Joining change',blue),(R,'Reading allowance',sea)]:
        txt(847,y,name,21,dim);txt(1220,y,str(v)+' µm',22,col,True,'rm')
        rect(847,y+22,847+v*30,y+32,col)
        y+=92
    line(847,539,1221,539)
    txt(847,578,'Total',22,ink,True);txt(1220,578,str(E+J+R)+' µm',25,ink,True,'rm')
    txt(847,644,'Assumed bounds for a trial',20,dim)
    return im
def sweep(index):
    row=data[index]
    banner('When does each requirement fail?','STATIC CASES   /   612 mL/min COMMAND')
    X=lambda z:108+z*26.5
    for label,key,limit,lo,hi,vals,colour,y in [
        ('Lowest passage flow (mL/min)','min_flow_mL_min',95,93,97,[93,94,95,96,97],sea,218),
        ('Highest straight passage loss (Pa)','max_loss_Pa',60,59.2,60.6,[59.2,59.6,60,60.4],blue,454)]:
        txt(108,y-36,label,22,ink,True)
        Y=lambda q:y+156*(hi-q)/(hi-lo)
        rect(X(0),y,X(R),y+156,'#e0f3f0')
        for v in vals:
            line(X(0),Y(v),X(25),Y(v),red if v==limit else grid,2 if v==limit else 1)
            txt(94,Y(v),f'{v:g}',18,red if v==limit else dim,v==limit,'rm')
        for i in (0,5,10,15,20,25):
            line(X(i),y,X(i),y+156,grid)
            if y==454:txt(X(i),y+181,str(i),18,dim,False,'mm')
        pts=[xy((X(i),Y(float(rc[key])))) for i,rc in enumerate(data)]
        assert all(y*2<=pt[1]<=(y+156)*2 for pt in pts)
        d.line(pts,fill=colour,width=4*scale)
        line(X(index),y,X(index),y+156,ink,1.6)
        circle(X(index),Y(float(row[key])),7,colour,'white',2)
    txt(435,683,'Reading allowance either side of 3 mm (µm)',21,ink,False,'mm')
    line(822,189,822,672)
    txt(859,197,'Reading allowance',20,dim,True)
    txt(859,242,'±'+str(index)+' µm',34,ink,True)
    txt(859,307,'Finished height bound',20,dim)
    txt(859,344,'±'+row['height_half_um']+' µm   /   limit ±20',23,sea if int(row['depth_ok']) else red,True)
    txt(859,409,'Flow floor   95 mL/min',20,dim)
    txt(859,448,'%.3f mL/min'%float(row['min_flow_mL_min']),26,sea if int(row['flow_ok']) else red,True)
    txt(859,515,'Loss ceiling   60 Pa',20,dim)
    txt(859,554,'%.3f Pa'%float(row['max_loss_Pa']),26,blue if int(row['loss_ok']) else red,True)
    line(859,605,1228,605)
    rect(859,635,884,659,'#e0f3f0',sea)
    txt(896,647,'Within the depth limit',19,ink,True)
    return im
def build():
    poster=open_view()
    poster.save(root/'budget.png')
    poster.resize((1280,720),Image.Resampling.LANCZOS).save(root/'poster.webp',quality=95)
    sweep(11).save(root/'limits.png')
    start(1200,630)
    txt(58,70,'Zaib Numerics     /     DC01',25,sea,True)
    txt(58,165,'Can a 3.011 mm groove pass inspection?',42,ink,True)
    section(60,370,6.1)
    txt(58,533,'Nominal section with the cover lifted',21,dim)
    line(723,253,723,542)
    txt(768,296,'Proposed reading',23,dim)
    txt(768,346,'3.000 ±0.010 mm',32,sea,True)
    txt(768,438,'Finished opening',23,dim)
    txt(768,487,'3.000 ±0.020 mm',32,ink,True)
    im.resize((1200,630),Image.Resampling.LANCZOS).save(root/'share.jpg',quality=95)
    states=[-1]*68
    for i in range(26): states+=[i]*(47 if i in (10,11,20) else 5)
    stops=[states.index(i)+23 for i in (10,11,20)]
    assert stops==[141,188,275]

    with (root/'frames.csv').open('w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['first_frame','last_frame','reading_half_um','pause_frame','pause_at_s'])
        for i in range(-1,26):
            n=states.index(i);end=n+states.count(i)-1
            pause=n+23 if i in (10,11,20) else None
            writer.writerow([n,end,i if i>=0 else 'section',pause,'' if pause is None else (pause+.5)/15])
    cmd=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','15',
         '-i','-','-an','-vcodec','libx264','-crf','17','-threads','3','-pix_fmt','yuv420p','-movflags','+faststart',str(root/'depth.mp4')]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    old=None
    for i in states:
        if i!=old:
            frame=poster if i==-1 else sweep(i)
            buf=frame.resize((1280,720),Image.Resampling.LANCZOS).tobytes()
            old=i
        p.stdin.write(buf)
    p.stdin.close();assert p.wait()==0
    print('Frames at 15 fps',len(states),'Pauses',stops)
if __name__=='__main__':build()
