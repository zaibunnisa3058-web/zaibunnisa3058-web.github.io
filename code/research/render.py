"""Render annotated research calculations. Source notes and requirements in README.md."""
from pathlib import Path
import csv,subprocess,argparse
from functools import lru_cache
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from matplotlib.colors import LinearSegmentedColormap
D=Path(__file__).resolve().parent
arg=argparse.ArgumentParser()
arg.add_argument('--cycle',type=Path,default=Path('cycle'))
arg.add_argument('--output',type=Path,default=D)
arg.add_argument('--media',type=Path,default=D.parent.parent/'media')
arg.add_argument('--fonts',type=Path,default=Path('/usr/share/fonts/truetype/dejavu'))
arg.add_argument('cases',nargs='*')
args=arg.parse_args()
for d in [args.output,args.media]:d.mkdir(exist_ok=True,parents=True)
ink='#112f48';muted='#425e71';teal='#006e70';blue='#195689';rust='#a3431f'
rule='#ccdee4';pale='#ecf4f7'
@lru_cache(None)
def font(size,b):
    return ImageFont.truetype(str(args.fonts/('DejaVuSans'+('-Bold' if b else '')+'.ttf')),size)
def text(x,y,t,size=24,c=ink,b=False,anchor='lm',limit=None):
    while limit and draw.textlength(t,font=font(size,b))>limit:size-=1
    bounds=draw.textbbox((x,y),t,font=font(size,b),anchor=anchor)
    assert min(bounds)>=0 and bounds[2]<1280 and bounds[3]<720 and size>=15,(bounds,t,size)
    draw.text((x,y),t,font=font(size,b),anchor=anchor,fill=c)
def line(x,y,X,Y,c=rule,w=2):draw.line((x,y,X,Y),fill=c,width=w)
def dot(x,y,c,r=7):draw.ellipse((x-r,y-r,x+r,y+r),fill=c)
def begin(area,title,tag):
    global im,draw
    im=Image.new('RGB',(1280,720),'white')
    draw=ImageDraw.Draw(im)
    text(48,40,area.upper(),19,teal,True,limit=665)
    text(1232,40,tag,20,muted,True,'rm',500)
    text(48,95,title,37,ink,True,limit=1180)
    line(48,142,1232,142)
def end(note,source):
    line(48,607,1232,607)
    text(48,646,note,22,ink,True,limit=1184)
    text(48,688,source,19,muted,limit=1184)
    return im
def metric(x,y,k,v,c):
    text(x,y,k,22,muted,limit=390)
    text(x,y+47,v,33,c,True,limit=390)
def bar(y,label,val,full,exact,c):
    text(650,y-32,label,20,ink,True)
    text(1215,y-32,exact,21,c,True,'rm')
    draw.rectangle((650,y,1215,y+29),fill=pale)
    draw.rectangle((650,y,650+565*val/full,y+29),fill=c)
def graph(xs,xt,yt,series,xlab,ylab,i):
    x,y,w,h=115,232,633,255
    u=lambda q:x+w*(q-xt[0])/(xt[-1]-xt[0])
    v=lambda q:y+h-h*(q-yt[0])/(yt[-1]-yt[0])
    text(52,182,ylab,21,ink,True,limit=688)
    for k in yt:
        line(x,v(k),x+w,v(k))
        text(x-18,v(k),f'{k:g}',19,muted,False,'rm')
    for k in xt:
        text(u(k),y+h+26,f'{k:g}',19,muted,False,'mm')
    text(x+w/2,565,xlab,21,ink,True,'mm')
    line(u(xs[i]),y-9,u(xs[i]),y+h,'#9bacbc',3)
    for row,c in series:
        draw.line([(u(a),v(b)) for a,b in zip(xs,row)],fill=c,width=5)
        dot(u(xs[i]),v(row[i]),c,9)
def write(k,h,rows):
    with (args.output/(k+'.csv')).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(h.split(','))
        w.writerows(rows)
def poses():return [0]*30+list(range(1,51))+[50]*30+list(range(51,101))+[100]*30
def reactor():
    fs=np.linspace(.5,.9,101)
    a=.5/fs
    b=.5/(1-fs)
    sd=np.sqrt(fs*(a-1)**2+(1-fs)*(b-1)**2)
    np.testing.assert_allclose(fs*a+(1-fs)*b,1)
    np.testing.assert_allclose(sd,(2*fs-1)/(2*np.sqrt(fs*(1-fs))))
    write('reactor','fraction_A,time_A_over_tau,time_B_over_tau,weighted_mean_over_tau,sd_over_tau',zip(fs,a,b,fs*a+(1-fs)*b,sd))
    for i in poses():
        f=fs[i]
        begin('Water treatment   /   Ideal paths','How early does most of the water leave?',f'Flow through path A    {100*f:.1f}%')
        graph(fs*100,[50,60,70,80,90],[0,1,2,3,4,5],[(a,teal),(b,blue)],'Flow through path A (%)','Travel time / nominal time',i)
        metric(818,202,f'Path A    /    {f:.1%} of flow',f'{a[i]:.3f} τ',teal)
        metric(818,335,f'Path B    /    {1-f:.1%} of flow',f'{b[i]:.3f} τ',blue)
        metric(818,468,'Mean weighted by flow','1.000 τ',ink)
        yield end('At fixed volume and total flow, the mean stays constant even as the two arrival times separate.',
                  'Equal volumes, ideal plug flow. Nominal time τ = V/Q. The assumed splits are independent of any client data.')
def fsi():
    r=np.linspace(1,4,301)
    params=(.4,1.,1.2)
    Y=np.array([r**(n-1) for n in params])
    np.testing.assert_allclose(Y[:,0],1)
    write('fsi','shear_rate_ratio,viscosity_ratio_n04,viscosity_ratio_n10,viscosity_ratio_n12',zip(r,*Y))
    for j in poses():
        i=j*2 if j<=50 else 100+4*(j-50)
        begin('Fluid and structure    /    Power law','How shear changes apparent viscosity',f'Shear rate   {r[i]:.2f} × reference')
        colors=[teal,blue,rust]
        graph(r,[1,1.5,2,2.5,3,3.5,4],[.4,.6,.8,1,1.2,1.4],list(zip(Y,colors)),
              'Shear rate / reference shear rate','Viscosity / reference viscosity',i)
        for k,(n,c,desc) in enumerate(zip(params,colors,['Shear thinning','Newtonian','Shear thickening'])):
            metric(818,213+129*k,f'{desc}   n = {n:.1f}',f'{Y[k,i]:.3f} ×',c)
        yield end('Each curve uses its own reference viscosity. The Newtonian ratio stays at one.',
                  'Power law calculation based on Verma et al. (2026). Plate stress requires a separate coupled calculation.')
def nano():
    kf=.613
    m=np.linspace(0,.05,101)
    def K(s):return kf*(s+2*kf+2*m*(s-kf))/(s+2*kf-m*(s-kf))
    ag,cu=K(429),K(76.5)
    np.testing.assert_allclose([ag[0],cu[0]],[kf,kf])
    write('nanofluid','volume_fraction,k_Ag_W_mK,k_CuO_W_mK,Ag_minus_CuO_W_mK',zip(m,ag,cu,ag-cu))
    for i in poses():
        begin('Natural convection    /    Mixture properties','Why two conductivities look almost equal',f'Particle volume fraction   {m[i]:.2%}')
        graph(m*100,[0,1,2,3,4,5],[0,.5,1,1.5,2],[(1000*(ag-cu),rust)],
              'Particle volume fraction (%)','Silver minus copper oxide   /   mW/(m·K)',i)
        metric(818,207,'Silver in water',f'{ag[i]:.6f} W/(m·K)',teal)
        metric(818,341,'Copper oxide in water',f'{cu[i]:.6f} W/(m·K)',blue)
        metric(818,475,'Conductivity difference',f'{(ag[i]-cu[i])*1000:.3f} mW/(m·K)',rust)
        yield end('The graph shows the gap. Conductivity alone cannot predict the velocity profiles.',
                  'Independent evaluation of Eq. 5, Un Nisa et al. (2019). The sweep covers assumed particle fractions from 0 to 5%.')
def cells():
    a,b=19.,6.1
    write('cells','range_without_C,range_with_C,drop_C,drop_pct',[[a,b,a-b,100*(a-b)/a]])
    for part in range(3):
        begin('Battery module    /    Manuscript','Temperature spread across four cells',f'Figure 10   /   Reading {part+1} of 3')
        text(48,181,'Top view   /   Schematic',22,ink,True)
        cx,cy=305,374
        for k in (-1,1):
            for j in (-1,1):
                x,y=cx+102*k,cy+94*j
                draw.ellipse([x-84,y-84,x+84,y+84],fill='#e5f1f5',outline='#638da5',width=3)
                draw.ellipse([x-67,y-67,x+67,y+67],outline='#c1dbe4',width=3)
        if part>0:
            draw.polygon([(cx,cy-65),(cx+65,cy),(cx,cy+65),(cx-65,cy)],fill='#e2a142',outline='#99541b',width=3)
        text(cx,573,['Open gap','Diamond insert','Diamond insert'][part],22,ink,True,'mm')
        text(650,181,'Line 7   /   Maximum minus minimum',22,ink,True)
        bar(252,'Open gap',a,20,'≈ 19.0 °C',blue)
        if part>0:bar(357,'Diamond insert',b,20,'≈ 6.1 °C',teal)
        for j in range(5):
            x=650+565*j/4
            line(x,435,x,442,ink,2)
            text(x,460,str(j*5),18,muted,False,'mm')
        if part==2:
            draw.rectangle((644,497,1223,566),fill=pale)
            text(666,531,'Spread reduced by about 12.9 °C  (68%)',23,teal,True,limit=545)
        else:text(650,537,'Common scale from 0 to 20 °C',21,muted)
        note=['The first bar is the difference between the highest and lowest readings along one line.',
              'Both bars refer to the same sampling line on the top plane.',
              'The spread narrows. The peak temperature of the whole module is a separate question.'][part]
        frame=end(note,'Un Nisa, Lavrentev and Tarokh   /   Manuscript, Figure 10. Layout only. No temperature field is inferred.')
        for _ in range(60):yield frame
def decomposition():
    samples=np.stack([np.fromfile(args.cycle/f'frame{i}.bin').reshape(123,303,2) for i in range(36)])
    x,y=np.meshgrid(np.arange(303)/300,(np.arange(123)+.5)/300)
    fluid=(x-.2)**2+(y-.2)**2>.05**2
    assert fluid.sum()==36571
    X=samples[:,fluid].reshape(36,-1).T
    X-=X.mean(1,keepdims=True)
    u,s,w=np.linalg.svd(X,full_matrices=False)
    archived=np.loadtxt(D.parent/'wake'/'modes.csv',delimiter=',',skiprows=1)
    np.testing.assert_allclose(s[:12],archived[:12,1],rtol=1e-7)
    records=[]
    res=[]
    for n in (2,8):
        B=X-(u[:,:n]*s[:n])@w[:n]
        z=np.zeros((36,123,303))
        z[:,fluid]=B[1::2].T
        ratio=np.linalg.norm(B)/np.linalg.norm(X)
        np.testing.assert_allclose(ratio,np.sqrt(1-(s[:n]@s[:n])/(s@s)))
        for j in range(36):
            records.append((n,j+1,ratio,np.linalg.norm(B[:,j])/np.linalg.norm(X[:,j]),abs(z[j]).max()))
        res.append(z)
    write('decomposition','modes,frame,cycle_error,frame_error,max_abs_v_residual_m_s',records)
    palette=LinearSegmentedColormap.from_list('field',['#1b407d','#338dcc','#c0e3ed','#fcfcf8','#f6d796','#d35e30','#8e2339'],N=768)
    def colour(arr):
        return Image.fromarray(palette(np.clip((arr+.35)/.70,0,1),bytes=True)[:,:,:3])
    for j in range(36):
        begin('Flow decomposition   /   Public example','What remains after reconstruction?',f'Frame  {j+1:02d} of 36      /      Re = 100')
        for k,pos in enumerate([42,662]):
            text(pos,189,['Two modes','Eight modes'][k],25,ink,True)
            text(pos+572,189,f'Frame error    {records[36*k+j][3]:.2%}',21,teal,True,'rm')
            w0,h0=572,232
            im.paste(colour(res[k][j,::-1]).resize((w0,h0),Image.Resampling.BILINEAR),(pos,224))
            draw.rectangle((pos,224,pos+w0,224+h0),outline=rule,width=2)
            Xc,Yc=pos+60.5*w0/303,224+h0-60*h0/123
            r=15*w0/303
            draw.ellipse((Xc-r,Yc-r,Xc+r,Yc+r),fill='white',outline=ink,width=2)
        text(48,533,'Transverse residual (m/s)',23,ink,True)
        im.paste(colour(np.tile(np.linspace(-.35,.35,520),(22,1))),(650,511))
        for xk,t in zip([650,910,1170],['−0.35','0','+0.35']):text(xk,560,t,19,muted,False,'mm')
        frame=end('Both panels use the same scale. Each frame error includes both velocity components.',
                  'Simulation minus reconstruction. One public cylinder cycle in slow motion. No university research fields are shown.')
        for _ in range(5):yield frame
cases={'cells':cells,'reactor':reactor,'nanofluid':nano,'fsi':fsi,'decomposition':decomposition}
for k in args.cases or list(cases):
    output=args.media/(k+'.mp4')
    proc=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','12','-i','-','-an','-c:v','libx264','-threads','2','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',str(output)],stdin=subprocess.PIPE)
    try:
        for j,frame in enumerate(cases[k]()):
            if j=={'cells':150,'reactor':116,'nanofluid':138,'fsi':135,'decomposition':7}[k]:
                frame.save(args.media/(k+'.webp'),quality=95)
            proc.stdin.write(frame.tobytes())
    finally:
        proc.stdin.close()
        if proc.wait():raise RuntimeError('FFmpeg failed')
    print(k,j+1,'frames')
