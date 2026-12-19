"""Data movies. Run from this directory after generating cp01/fields, rom/plots.npz
and wake/cycle. Use a local ffmpeg build with libx264, and DejaVu Sans.
Example: python films.py thermal wake pod rom sensors spod bracket plate skid
"""
import numpy as np,subprocess,sys,os
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
from functools import lru_cache
from matplotlib.colors import LinearSegmentedColormap
from matplotlib import colormaps
from matplotlib.font_manager import findfont,FontProperties
from scipy.ndimage import distance_transform_edt
W,H=1152,648
out=Path('../media');out.mkdir(exist_ok=True)
ink='#102c43'; dim='#435e70'; blue='#2866ad'; teal='#007878'; red='#bd4b32'; grey='#ccdae2'
@lru_cache(None)
def font(n,b):
    return ImageFont.truetype(findfont(FontProperties(family='DejaVu Sans',weight='bold' if b else 'normal')),n)
def txt(x,y,s,n=21,c=ink,b=False,align='la'):
    d.text((x,y),s,font=font(n,b),fill=c,anchor=align)
def line(p,c=grey,w=2):d.line(p,fill=c,width=w,joint='curve')
def start(title,label):
    global im,d
    im=Image.new('RGB',(W,H),'#fbfcfd');d=ImageDraw.Draw(im)
    txt(44,24,title,32,ink,True);txt(W-44,33,label,21,teal,True,'ra')
    line([(44,80),(W-44,80)])
def video(name,rate,frames,poster,repeat=1,crf=20):
    cmd=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(rate),'-i','-','-an','-vcodec','libx264','-preset','fast','-threads','3','-crf',str(crf),'-pix_fmt','yuv420p','-movflags','+faststart',str(out/(name+'.mp4'))]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    loop=[]
    for j,frame in enumerate(frames):
        if j==poster:frame.save(out/(name+'.webp'),quality=93)
        buf=frame.tobytes()
        p.stdin.write(buf)
        if repeat>1:loop.append(buf)
    for i in range(repeat-1):
        for buf in loop:p.stdin.write(buf)
    p.stdin.close()
    assert p.wait()==0
    print(name,'frames',(j+1)*repeat,flush=True)
def palette(colors):return LinearSegmentedColormap.from_list('map',colors,N=1024)
div=palette(['#103a76','#007abc','#47c1cb','#c7efea','#fafbf6','#ffdf9d','#ff9755','#d94130','#921636'])
heat=colormaps['inferno']
flow=colormaps['viridis']
def raster(array,x,y,w,h,cm,low,high,smooth=True):
    values=(np.flipud(array)-low)/(high-low)
    pic=Image.fromarray(cm(values,bytes=True)[:,:,:3])
    im.paste(pic.resize((w,h),Image.Resampling.BILINEAR if smooth else Image.Resampling.NEAREST),(x,y))
def legend(x,y,w,cm,a,b,title):
    txt(x,y-36,title,19,dim,True)
    raster(np.linspace(0,1,w)[None,:],x,y,w,15,cm,0,1)
    for v in np.linspace(0,1,5):
        txt(x+v*w,y+22,f'{a+(b-a)*v:g}'.replace('-','−'),18,dim,False,'la' if v==0 else ('ra' if v==1 else 'ma'))
def chart(box,X,ys,xlim,ylim,ntx,nty,label,focus=None):
    x0,y0,x1,y1=box
    x=lambda p:x0+(p-xlim[0])/(xlim[1]-xlim[0])*(x1-x0)
    y=lambda p:y1-(p-ylim[0])/(ylim[1]-ylim[0])*(y1-y0)
    for k in np.linspace(*ylim,nty):
        line([(x0,y(k)),(x1,y(k))],grey,1);txt(x0-12,y(k),f'{k:g}',17,dim,False,'rm')
    for k in np.linspace(*xlim,ntx):
        txt(x(k),y1+11,f'{k:g}',17,dim,False,'ma')
    txt((x0+x1)//2,y1+40,label,18,dim,False,'ma')
    if focus is not None:line([(x(X[focus]),y0),(x(X[focus]),y1)],ink,2)
    for data,c in ys:
        line(list(zip(x(X),y(data))),c,4)
        if focus is not None:
            i,j=x(X[focus]),y(data[focus]);d.ellipse((i-7,j-7,i+7,j+7),fill=c,outline='white',width=2)
def thermal():
    fields=[np.load(Path('cp01/fields')/(s+'.npz')) for s in ['uniform','pad']]
    T=[q['T'] for q in fields]
    peaks=[q['base'].max(axis=1) for q in fields]
    x=fields[0]['x']
    for i in list(range(0,360,2))+[359]:
        start('Heat spreading in a liquid cold plate',f'x = {x[i]:.2f} mm')
        for j,(tag,c) in enumerate([('Full length',teal),('36 mm strip',red)]):
            px=44+j*340
            txt(px,111,tag,21,c,True)
            raster(T[j][i],px,161,308,264,heat,25,41,False)
            d.rectangle((px+110,161+66,px+198,161+132),outline='white',width=2)
            if j==0 or 72<x[i]<108:line([(px,429),(px+308,429)],red,5)
            txt(px,445,f'Base peak   {peaks[j][i]:.2f} °C',19,c,True)
        txt(766,111,'Peak along the base (°C)',20,ink,True)
        d.rectangle((898,163,962,403),fill='#f8e8dc')
        chart((770,163,1090,403),x,list(zip(peaks,[teal,red])),(0,180),(25,45),5,5,'Distance from inlet (mm)',i)
        legend(44,536,434,heat,25,41,'Section temperature (°C)')
        txt(522,498,'One repeated lane, 14 × 12 mm',20,ink,True)
        txt(522,531,'White outline   4 × 3 mm water passage',19,dim)
        txt(522,564,'Red line   heated surface at this station',19,dim)
        yield im
def cycle():
    A=np.stack([np.fromfile(Path('wake/cycle')/f'frame{k}.bin').reshape(123,303,2) for k in range(36)])
    x,y=np.meshgrid(np.arange(303)/300,(np.arange(123)+.5)/300)
    return A,(x-.2)**2+(y-.2)**2<=.05**2
def wake():
    A,solid=cycle()
    for j,Z in enumerate(A):
        start('Vortex shedding behind a cylinder',f't = {12-(2489-int(j*2489/36+.5))/7500:.4f} s')
        Z[solid]=np.nan
        w=np.gradient(Z[:,:,1],1/300,axis=1)-np.gradient(Z[:,:,0],1/300,axis=0)
        w=w[tuple(distance_transform_edt(np.isnan(w),return_indices=True,return_distances=False))]
        raster(w,60,99,1010,410,div,-32,32)
        d.ellipse((211.667,259,311.667,359),fill='white',outline=ink,width=2)
        legend(60,566,420,div,-32,32,'Vorticity (1/s)   ·   scale clipped')
        txt(534,532,'Re = 100     D = 0.10 m     U = 1 m/s',22,ink,True)
        txt(534,572,'One simulated cycle, replayed four times',19,dim)
        yield im
def pair(A,B,tag1,tag2,high,n,titles,labels,legendtext,notes,solid=False,piv=None):
    for i in range(n):
        start(titles,labels(i))
        for j,(arr,name) in enumerate([(A,tag1),(B,tag2)]):
            x=44+j*552
            txt(x,124,name,23,ink,True)
            raster(arr[i],x,179,505,205,div,-high,high)
            if solid:d.ellipse((x+75.83,259,x+125.83,309),fill='white',outline=ink,width=2)
            if j==1 and piv is not None:
                for k in piv:
                    px=x+(k//2%101+.5)*5; py=179+(40-k//202+.5)*5
                    d.ellipse((px-6,py-6,px+6,py+6),fill=ink,outline='white',width=2)
        a,b=notes(i)
        txt(44,407,a,22,teal,True);txt(44,449,b,20,dim)
        legend(44,536,716,div,-high,high,legendtext)
        txt(810,504,'Window size',18,dim,True)
        txt(810,538,'1.01 m × 0.41 m',22,ink,True)
        yield im
def pod():
    A,solid=cycle()
    M=A[:,~solid,:].reshape(36,-1).T
    M-=M.mean(axis=1,keepdims=True)
    U,s,V=np.linalg.svd(M,full_matrices=False)
    R=(U[:,:2]*s[:2])@V[:2]
    def field(X):
        Z=np.zeros(A.shape[:3]);Z[:,~solid]=X.T[:,1::2]
        return Z
    err=np.linalg.norm(M-R,axis=0)/np.linalg.norm(M,axis=0)
    yield from pair(field(M),field(R),'Simulation fluctuation','Two POD modes',1.2,36,'Reconstructing one shedding cycle',
      lambda i:f'Frame {i+1:02} of 36','Transverse fluctuation (m/s)   ·   clipped scale',
      lambda i:(f'Frame error   {err[i]:.1%}    /    Cycle error   {np.linalg.norm(M-R)/np.linalg.norm(M):.1%}',
      'Both velocity components enter the error. The same cycle supplies the modes.'),True)
def modes(name):
    Z=np.load('rom/plots.npz')
    def v(A):return A.T.reshape(-1,41,101,2)[:,:,:,1]
    if name=='spod':
        def wave(k):
            q=v(Z['spod'][k][:,None])
            return (q*np.exp(2j*np.pi*(k+1)*np.arange(60)[:,None,None]/60)).real/np.abs(q).max()
        yield from pair(wave(0),wave(1),'3 Hz   /   leading mode','6 Hz   /   leading mode',1.,60,'Spectral modes in the wake',
          lambda i:f'Phase at 3 Hz    {i*6}°','Transverse mode amplitude   ·   normalized separately',
          lambda i:('Two oscillations on the right for every one on the left.',
          'Each mode has an arbitrary phase origin. Colours show shape, not energy.'))
    else:
        A=Z['ref']; forecast=name=='rom';B=Z['pred'] if forecast else Z['sensed']
        err=np.linalg.norm(A-B,axis=0)/np.linalg.norm(A,axis=0)
        total=np.linalg.norm(A-B)/np.linalg.norm(A)
        yield from pair(v(A),v(B),'Simulation fluctuation','DMD forecast' if forecast else 'POD reconstruction',1.2,240,
          'A four second wake forecast' if forecast else 'Reconstructing flow from eight readings',
          lambda i:f't = {14+i/60:.3f} s','Transverse fluctuation (m/s)   ·   clipped scale',
          lambda i:(f'Frame error   {err[i]:.2%}    /    Full test error   {total:.2%}',
          'The model advances from the last training frame with no corrections.' if forecast else
          'Dots mark the eight simulated measurements used at each instant.'),piv=None if forecast else Z['piv'])
def plate():
    from cooling_network import height_study
    from duct_section import velocity
    cuts=np.arange(101)
    q=np.array([height_study(i)[0][3] for i in cuts])
    for i in cuts:
        f,p=height_study(i)
        a,Q=velocity(.002,.001-i*1e-6,.08,p,400,200)
        assert abs(Q/f[3]-1)<.0001
        start('Channel height and flow distribution',f'Height loss   {i} µm')
        txt(44,115,'Channel 4   /   axial speed',22,ink,True)
        height=round(250*(1-i*.001))
        raster(a,44,415-height,500,height,flow,0,1.4)
        txt(613,115,'Channel 4 flow (mL/min)',22,ink,True)
        chart((657,165,1082,415),cuts,[(q*1000,teal)],(0,100),(65,85),6,5,'Height loss (µm)',i)
        legend(44,482,500,flow,0,1.4,'Speed (m/s)')
        txt(44,554,f'2.000 × {1-i*.001:.3f} mm',22,ink,True)
        txt(620,512,f'{q[i]*1000:.2f} mL/min     ·     {p:.2f} Pa',22,teal,True)
        txt(620,554,'Total flow held at 0.50 L/min',20,dim)
        yield im
def bracket():
    from structural import arm
    import matplotlib.tri as tri
    p,t,u,vm,tip,F,M=arm(320,64)
    loads=np.arange(0,401,4)
    # Equal coordinate scale for both axes. Sample each triangle without nodal smoothing.
    x,y=np.meshgrid((np.arange(1040)+.5)/7-.5,(np.arange(294)+.5)/7-30)
    for i,load in enumerate(loads):
        start('Bending of a steel bracket arm',f'End load   {load} N')
        scale=load/400
        pts=p+30*scale*u
        f=tri.Triangulation(*pts.T,triangles=t).get_trifinder()
        a=f(x,y)
        arr=np.where(a<0,np.nan,scale*vm[a])
        cm=colormaps['plasma'].with_extremes(bad='#fbfcfd')
        raster(arr,67,109,1040,294,cm,0,110,False)
        line([(70,155),(1050,155),(1050,211),(70,211)],'#99aeba',1)
        line([(70,135),(70,231)],ink,6)
        top=155+tip*scale*7*30
        if load:
            line([(1050,top-52),(1050,top-5)],ink,3)
            d.polygon([(1040,top-18),(1060,top-18),(1050,top)],fill=ink)
        txt(122,257,'Displacement shown at 30×',21,dim)
        txt(122,296,'Independent static loads',21,dim)
        legend(54,476,511,cm,0,110,'von Mises stress (MPa)   ·   capped at 110')
        txt(54,554,'140 × 8 mm section, 50 mm thickness',20,dim)
        txt(649,429,'Mean tip displacement',21,ink,True)
        txt(649,467,f'{tip*scale:.4f} mm',40,teal,True)
        txt(649,537,f'Clamp moment    {M*scale/1000:.2f} N·m',21,dim)
        yield im
def skid():
    from structural import rail
    x,q,ref=rail(64)
    for i in range(101):
        start('Bending of a single support rail',f'Each load   {5*i} N')
        txt(46,108,'Downward displacement (mm)',20,ink,True)
        X=x*1000
        chart((110,164,1040,430),X,[(q*i/100,teal)],(0,1200),(0.20,0),7,5,'Position along the rail (mm)')
        for j in [16,48]:
            pos=110+930*j/64; end=164+266*q[j]*i/100/.2
            if i:
                line([(pos,end-58),(pos,end-8)],ink,3);d.polygon([(pos-9,end-18),(pos+9,end-18),(pos,end)],fill=ink)
        txt(46,524,f'Midspan   {ref*i/100:.4f} mm',28,teal,True)
        txt(46,570,'64 beam elements   /   simple supports   /   static load sweep',20,dim)
        yield im
def heatpod():
    M=np.load('cp01/validation.npz')
    for q,T,S in zip(M['flows'],M['test'],M['model']):
        start('Cold plate temperatures at omitted flows',f'{q:.3f} L/min')
        for j,(tag,A) in enumerate([('Finite volume solution',T),('Three POD modes',S)]):
            px=44+j*550
            txt(px,111,tag,22,ink,True)
            raster(np.tile(A,(1,6)).T,px,159,510,238,heat,27,44)
            txt(px,415,f'Peak   {A.max():.4f} °C',21,ink,True)
        legend(44,514,460,heat,27,44,'Underside temperature (°C)')
        txt(594,474,f'Peak difference   {(S.max()-T.max())*1000:+.2f} mK',22,teal,True)
        txt(594,516,'Six separate flow settings, 120 W each',20,dim)
        txt(594,553,'Each view covers 180 × 84 mm',20,dim)
        for k in range(24):yield im
def energy():
    from cooling_network import energy_study
    q=np.linspace(.3,1.2,121)
    p,rise=np.array([energy_study(x) for x in q]).T
    for i,f in enumerate(q):
        start('Cooling at a fixed input of 120 W',f'{f:.4f} L/min')
        for j,(name,values,c,Y) in enumerate([('Bulk water temperature rise (K)',rise,teal,6),('Channel friction loss (Pa)',p,red,120)]):
            px=97+540*j
            txt(px-18,129,name,22,ink,True)
            chart((px,183,px+430,407),q,[(values,c)],(.3,1.2),(0,Y),4,5,'Total flow (L/min)',i)
        txt(97,515,f'{rise[i]:.3f} K',31,teal,True)
        txt(637,515,f'{p[i]:.2f} Pa',31,red,True)
        txt(97,567,'Six straight water channels   /   180 × 4 × 3 mm per channel',20,dim)
        yield im
if __name__=='__main__':
    settings={'energy':(12,40,1),'heatpod':(12,0,1),'thermal':(15,94,1),'bracket':(10,98,1),'plate':(10,85,1),'skid':(10,94,1),
              'pod':(15,5,4),'wake':(15,5,4),'rom':(18,36,1),'sensors':(18,36,1),'spod':(20,7,3)}
    for name in sys.argv[1:] or settings:
        rate,poster,count=settings[name]
        frames=modes(name) if name in ('rom','sensors','spod') else globals()[name]()
        video(name,rate,frames,poster,count,crf=22 if name in ('sensors','rom') else 20)
