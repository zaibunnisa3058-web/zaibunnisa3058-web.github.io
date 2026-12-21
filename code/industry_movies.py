"""Run from code after design, CAD and Blender. First part uses CAD meshes, second uses solver data."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
import films as F
def pane(job,k):
    image=Image.open(Path(job,'render',f'frame{k:03}.png')).convert('RGBA')
    return image.resize((616,518),Image.Resampling.LANCZOS)
def assembly(job):
    rack=job=='rack'
    label='DC01   /   Server cold plate' if rack else 'WR01   /   Pump wear ring'
    lines=([('01   Cover','3.00 ±0.03 mm'),('02   Six passages','4.00 ±0.03 mm wide','3.00 ±0.02 mm deep'),('03   Base','180 × 100 × 9 mm')] if rack else
           [('01   Housing bore','Ø50.000 to 50.015 mm'),('02   Bronze ring','OD   50.040 to 50.055 mm','ID     40.000 to 40.015 mm'),('03   Rotor land','Ø39.830 to 39.840 mm')])
    for k in list(range(81))+[80]*23:
        F.start(label,'Exploded CAD view')
        picture=pane(job,k)
        F.im.paste(picture,(16,91),picture)
        F.line([(647,123),(647,530)])
        for j,(lead,*entries) in enumerate(lines):
            y=(130,250,407)[j]
            F.txt(683,y,lead,22,F.teal,True)
            for order,entry in enumerate(entries):F.txt(683,y+40+order*34,entry,24,F.ink)
        F.txt(44,582,('Cover lifted for clarity. The holes are drilled through the joined parts.' if rack else
           'Fitted shapes shown apart. The listed sizes are measured before fitting.'),20,F.dim)
        if k==80:
            crop=picture.crop(picture.getbbox());crop.save(Path(job,'exploded.webp'),quality=91)
        yield F.im
def rackdata():
    M=np.loadtxt('rack/header.csv',delimiter=',',skiprows=1)
    for j,r in enumerate(M):
        F.start('Will each channel receive enough water?',f'Pressure deficit   {r[0]:.2f} Pa')
        F.txt(46,126,'Flow per channel (mL/min)',23,F.ink,True)
        F.txt(606,126,'Channel 4 share of equal flow (%)',22,F.ink,True)
        for i in range(6):
            v=1000*r[1 if i==3 else 2]
            y=198+i*50
            col=F.red if i==3 else F.teal
            F.txt(46,y-15,'C'+str(i+1),18,F.ink,True)
            F.d.rectangle((96,y-13,96+v*3.48,y+6),fill=col)
            F.txt(466,y-16,f'{v:.2f}',19,col,True)
        F.line([(426.6,173),(426.6,474)],F.ink,2)
        F.txt(249,484,'Line at 95 mL/min',18,F.dim)
        F.chart((653,188,1075,437),M[:,0],[(M[:,5],F.blue),(0*M[:,0]+95,F.red)],(0,3),(90,96),7,4,'Pressure deficit (Pa)',j)
        F.txt(48,548,'Total flow   0.60 L/min',22,F.ink,True)
        F.txt(606,547,f'Channel 4   {r[5]:.2f}%    /    target   95%',22,F.teal if r[5]>=95 else F.red,True)
        F.txt(48,592,'Independent steady cases. One narrow channel sees less available pressure.',19,F.dim)
        yield F.im
def ringdata():
    M=np.loadtxt('ring/fit.csv',delimiter=',',skiprows=1)
    for j,r in enumerate(M):
        F.start('How the press fit closes the bore',f'Diametral fit   {r[0]:.2f} µm')
        F.txt(60,123,'Contact pressure (MPa)',23,F.ink,True)
        F.txt(605,123,'Minimum local gap (µm)',23,F.ink,True)
        for x,idx,yl,col in [(96,2,(8,24),F.teal),(641,5,(42,58),F.blue)]:
            F.chart((x,186,x+422,421),M[:,0],[(M[:,idx],col)],(25,55),yl,7,5,'Diametral interference (µm)',j)
        F.txt(60,512,f'{r[2]:.2f} MPa',29,F.teal,True)
        F.txt(605,512,f'{r[5]:.2f} µm',29,F.blue,True)
        F.txt(60,575,'At 20 °C with 20 µm axis offset. Bore and rotor sizes held at their B midpoints.',20,F.dim)
        yield F.im
if __name__=='__main__':
    from itertools import chain
    for job,detail in [('rack',rackdata),('ring',ringdata)]:
        if len(sys.argv)>1 and job not in sys.argv[1:]:continue
        frames=chain(assembly(job),detail())
        if job=='rack':
            from rack.window_plot import movie
            frames=chain(frames,movie())
        F.video(job,15,frames,83,crf=22)
