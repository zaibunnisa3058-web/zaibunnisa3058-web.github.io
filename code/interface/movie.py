"""Run in code/interface after CAD rendering. Needs the supplied code/films.py."""
from pathlib import Path
import sys
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import films as f
from thermal import solve,heater,REF,P
f.out=Path('../../media')
f.out.mkdir(exist_ok=True)
def frames():
    for k in list(range(81))+[80]*23:
        f.start('TI01   /   Electronics cooling fixture','Exploded CAD view')
        orig=Image.open(f'render/frame{k:03d}.png').convert('RGBA')
        x,y,u,v=orig.getbbox()
        assert x>1 and y>1 and u<orig.width-1 and v<orig.height-1
        image=orig.resize((572,481),Image.Resampling.LANCZOS)
        f.im.paste(image,(28,96),image)
        if k==80:orig.crop((x,y,u,v)).save('exploded.webp',quality=94)
        f.line([(632,110),(632,543)])
        for i,(label,value) in enumerate([('Cooling lid','100 × 64 × 6 mm'),('Thermal pad','1.00 mm free, 0.80 mm fitted'),('Heater and stops','6.00 mm and 6.80 mm high'),('Fixture bed','124 × 64 × 6 mm')]):
            f.txt(672,120+107*i,label,22,f.teal,True)
            f.txt(672,160+107*i,value,23,f.ink)
        f.txt(44,586,'The lid seats on both stops. The pad is shown at its installed thickness.',21,f.dim)
        yield f.im
    x,y,hot,cold,out=solve(4)
    t=heater(hot.max(),.8)
    for s in np.linspace(0,1,121):
        f.start('Heat spreading through the lid',f'Steady load    {P*s:.1f} W')
        for x0,field,title in [(44,hot,'Pad side'),(608,cold,'Coolant side')]:
            val=REF+s*(field-REF)
            f.txt(x0,106,title,22,f.ink,True)
            f.txt(x0+500,106,f'Peak   {val.max():.2f} °C',22,f.teal,True,'ra')
            f.raster(val,x0,154,500,320,f.heat,30,40)
        f.legend(44,542,500,f.heat,30,40,'Lid temperature (°C)')
        f.txt(608,507,'Heater surface at a 0.80 mm gap',21,f.dim)
        f.txt(608,543,f'{REF+s*(t-REF):.2f} °C',28,f.teal,True)
        f.txt(44,602,'Independent steady cases   /   100 × 64 mm faces   /   30 °C coolant',19,f.dim)
        yield f.im
if __name__=='__main__':f.video('interface',15,frames(),90,crf=21)
