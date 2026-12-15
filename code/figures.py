"""Render independent engineering examples with Matplotlib.
Run after the three calculation scripts. Plots go to ./figures.
"""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.cm import ScalarMappable
from structural import arm,rail
from duct_section import velocity
from cooling_network import height_study,energy_study

out=Path('figures')
out.mkdir(exist_ok=True)
ink,teal,orange,muted,grid,pale='#18364a','#08746f','#ae4f28','#4c6474','#d5e1e6','#f5f8fa'
plt.rcParams.update({'font.size':12,'text.color':ink,'axes.labelcolor':muted,
  'axes.edgecolor':grid,'xtick.color':muted,'ytick.color':muted,'axes.facecolor':pale,
  'axes.spines.top':False,'axes.spines.right':False,'axes.axisbelow':True,
  'svg.fonttype':'none','svg.hashsalt':'zaibflow','lines.linewidth':2.4})
def page(title,subtitle):
    f=plt.figure(figsize=(9,5),facecolor=pale)
    f.text(.058,.895,title,size=19,weight='bold')
    f.text(.058,.825,subtitle,size=12.5,color=muted)
    return f
def plot(f,left=.12,bottom=.18,width=.82,height=.54):
    ax=f.add_axes([left,bottom,width,height])
    ax.grid(axis='y',color=grid)
    return ax
def save(f,name,ext='svg'):
    f.savefig(out/(name+'.'+ext),dpi=155,metadata=({'Date':None} if ext=='svg' else {}))
    plt.close(f)
def dim(ax,a,b,label,offset=(0,3),rot=0):
    ax.annotate('',xy=a,xytext=b,arrowprops=dict(arrowstyle='<->',color=muted,lw=1.1,shrinkA=0,shrinkB=0))
    ax.text(*((np.array(a)+b)/2+offset),label,ha='center',va='center',rotation=rot,
            fontsize=12,color=ink,backgroundcolor=pale)
def plain(f,box,xlim,ylim,equal=False):
    ax=f.add_axes(box)
    ax.set(xlim=xlim,ylim=ylim)
    ax.axis('off')
    if equal:ax.set_aspect('equal')
    return ax

def duct():
    f=page('Velocity across channel 4','Numerical cross sections   /   0.50 L/min across six channels')
    field=LinearSegmentedColormap.from_list('speed',['#152e50','#115c87','#129b9b','#6ccdbb','#f8dc75','#f28c49'])
    for index,cut in enumerate((0,100)):
        h=1-cut/1000
        qs,dp=height_study(cut)
        data,q=velocity(.002,h/1000,.08,dp,400,round(h*200))
        left=.068+.472*index
        ax=f.add_axes([left,.363,.397,.3573])
        ax.set(xlim=(0,2),ylim=(0,1))
        ax.pcolormesh(np.linspace(0,2,401),np.linspace(0,h,len(data)),data,vmin=0,vmax=1.4,cmap=field,shading='gouraud')
        ax.set_aspect('equal')
        ax.contour(np.linspace(0,2,401),np.linspace(0,h,len(data)),data,
                   levels=np.arange(.15,1.4,.2),colors='white',alpha=.48,linewidths=.66)
        ax.axis('off')
        if index:ax.add_patch(Rectangle((0,.9),2,.1,facecolor='#dce5e9',edgecolor='#859daa',hatch='////',lw=.5))
        f.text(left,.742,'2.00 × %.2f mm'%h,weight='bold',size=13)
        f.text(left,.302,'Peak   %.3f m/s'%data.max(),size=12.5,color=ink)
    scale=f.add_axes([.094,.18,.812,.036])
    f.colorbar(ScalarMappable(norm=Normalize(0,1.4),cmap=field),cax=scale,orientation='horizontal',ticks=np.arange(0,1.41,.2))
    f.text(.5,.037,'Axial speed (m/s)',ha='center',size=12,color=muted)
    save(f,'duct','png')
    f=page('One shallow passage','Fully developed laminar flow   /   six parallel rectangular channels')
    ax=plain(f,[.05,.1,.51,.63],(-13,78),(-4,50))
    for i in range(6):
        y=40-i*7
        ax.add_patch(Rectangle((2,y),64,3,color=orange if i==3 else '#2f9094'))
        ax.text(-1,y+1.5,str(i+1),va='center',ha='right')
        ax.annotate('',xy=(74,y+1.5),xytext=(67,y+1.5),arrowprops=dict(arrowstyle='->',color=ink))
    dim(ax,(2,48),(66,48),'80 mm',(0,0))
    ax=plain(f,[.57,.1,.38,.63],(-.6,2.7),(-.6,2.08),True)
    ax.add_patch(Rectangle((0,0),2,.9,facecolor='#bde1e2',ec=teal))
    ax.add_patch(Rectangle((0,.90),2,.10,facecolor='#f6dbca',edgecolor=orange,hatch='///'))
    dim(ax,(0,-.23),(2,-.23),'2.00 mm',(0,0))
    dim(ax,(2.22,0),(2.22,.9),'0.90 mm',(.2,0),90)
    ax.text(1,1.73,'Channel 4',ha='center',weight='bold')
    ax.text(1,1.36,'0.10 mm reduction',ha='center',color=orange)
    ax.text(1,.43,'Water',ha='center',color=teal,weight='bold')
    f.text(.058,.045,'Schematic. Channel spacing and header geometry are outside the model.',fontsize=11.5,color=muted)
    save(f,'section')
    f=page('The flow moves into the other five channels','Calculated branch flows at a fixed total flow of 0.50 L/min')
    ax=plot(f,.115,.16,.835,.512)
    x=np.arange(1,7)
    for cut,sign,col in [(0,-1,'#9fb3c1'),(100,1,teal)]:
        q,_=height_study(cut)
        ax.bar(x+.18*sign,q,.35,color=col,label='1.00 mm in all six' if not cut else '0.90 mm in channel 4')
    ax.set(xlabel='Channel number',ylabel='Flow (L/min)',xticks=x,ylim=(0,.10))
    ax.legend(loc='lower center',bbox_to_anchor=(.5,1.0),ncol=2,frameon=False,fontsize=11)
    save(f,'plate')

def energy():
    f=page('Cold plate dimensions','Plan and end section   /   all dimensions in mm')
    ax=plain(f,[.02,.1,.64,.69],(-20,198),(-12,117),True)
    ax.add_patch(Rectangle((0,0),180,100,facecolor='#dae3e8',ec=ink))
    for j in range(6):
        ax.add_patch(Rectangle((0,13+j*14),180,4,color=teal))
    for x in [12,64,116,168]:
        for y in [5,95]:ax.add_patch(Circle((x,y),2.5,edgecolor=ink,facecolor='white'))
    dim(ax,(0,108),(180,108),'180',(0,0))
    dim(ax,(-9,0),(-9,100),'100',(0,0),90)
    ax=plain(f,[.666,.12,.31,.62],(-2,20),(-2,20),True)
    ax.add_patch(Polygon([(0,0),(14,0),(14,9),(9,9),(9,6),(5,6),(5,9),(0,9)],closed=True,ec=ink,fc='#dae3e8'))
    ax.add_patch(Rectangle((5,6),4,3,color=teal))
    ax.add_patch(Rectangle((0,9),14,3,ec=ink,fc='#b6cbd5'))
    ax.text(7,18,'One channel pitch',ha='center',weight='bold')
    ax.text(7,15.5,'4 wide × 3 deep',ha='center',color=teal)
    dim(ax,(0,-1.5),(14,-1.5),'14',(0,0))
    dim(ax,(15.4,0),(15.4,12),'12',(1.25,0),90)
    f.text(.055,.05,'Six passages   ·   9 mm base   ·   3 mm cover   ·   eight Ø5 mm holes',color=muted)
    save(f,'coldplate')
    f=page('Flow, pressure loss and bulk warming','Six channels, 4 × 3 mm each   /   total heat input of 120 W')
    qs=np.linspace(.3,1.2,121)
    dp,tr=np.array([energy_study(q) for q in qs]).T
    for i,(vals,c,lab,top,tag) in enumerate([(dp,teal,'Friction loss (Pa)',125,'54.80 Pa'),(tr,orange,'Coolant rise (K)',6.5,'2.88 K')]):
        ax=plot(f,.098+i*.486,.185,.36,.54)
        ax.plot(qs,vals,color=c)
        ax.set(xlim=(.3,1.2),xticks=[.3,.6,.9,1.2],ylim=(0,top),xlabel='Total flow (L/min)',ylabel=lab)
        ax.axvline(.6,ls=':',color='#92a8b6',lw=1.2)
        ax.plot(qs[40],vals[40],'o',color=c)
        ax.text(.63,vals[40]+(.055 if i else -.115)*top,tag,color=c,weight='bold')
    save(f,'energy')

def structures():
    f=page('Skid rail under two equal loads','Single steel rail   /   1,200 mm span   /   80 × 40 × 4 mm hollow section')
    x,d,ref=rail(64)
    xx=x*1000
    ax=plot(f,.12,.16,.79,.35)
    ax.plot(xx,d,color=teal)
    ax.fill_between(xx,0,d,color=teal,alpha=.13)
    ax.set(xlim=(0,1200),ylim=(.215,0),xticks=[0,300,600,900,1200],ylabel='Deflection (mm)',xlabel='Position along rail (mm)')
    ax.text(600,.12,'%.3f mm'%ref,ha='center',weight='bold',color=teal)
    ax=plain(f,[.12,.535,.79,.225],(0,1200),(0,1))
    ax.plot([0,1200],[.23,.23],lw=6,color=ink)
    for x0 in [300,900]:
        ax.annotate('',xy=(x0,.25),xytext=(x0,.81),arrowprops=dict(arrowstyle='-|>',color=orange,lw=2))
        ax.text(x0,.82,'500 N',ha='center',color=orange)
    for x0 in [0,1200]:ax.plot(x0,.105,'^',c=ink,ms=11,clip_on=False)
    save(f,'skid')
    f=page('Bracket arm displacement','Plane stress   /   fixed left edge   /   400 N distributed over the right edge')
    ax=plot(f,.123,.16,.816,.30)
    cases=np.loadtxt('arm.csv',delimiter=',',skiprows=1)
    ax.set_xscale('log')
    ax.plot(cases[:,2],cases[:,3],'-o',color=teal)
    ax.axhline(.8575,ls='--',color=orange,lw=1.6)
    ax.set(ylim=(.35,.94),ylabel='Tip (mm)',xlabel='Linear triangles')
    ax.set_xticks(cases[:,2],[f'{v:,.0f}' for v in cases[:,2]])
    ax.minorticks_off()
    ax.text(3600,.495,'Beam reference  0.8575 mm',fontsize=11,color=orange)
    xy,t,u,vm,tip,*_=arm(320,64)
    ax=plain(f,[.08,.565,.87,.22],(-2,142),(-5,10))
    ax.tripcolor(*xy.T,t,-u[:,1],shading='gouraud',cmap='viridis',vmin=0,vmax=.86)
    ax.set_aspect('equal')
    f.text(.095,.754,'140 × 8 mm side view    ·    50 mm wide',fontsize=11.5,weight='bold')
    f.text(.095,.567,'Fixed    ·    0 mm',fontsize=11.5)
    f.text(.935,.567,'Free end    ·    %.5f mm'%tip,ha='right',fontsize=11.5)
    save(f,'bracket','png')
    f=page('Von Mises stress in the cantilever arm','Plane stress   /   40,960 triangles   /   equivalent stress in MPa')
    ax=plain(f,[.065,.36,.87,.37],(-1,141),(-14,10),True)
    field=ax.tripcolor(*(xy+u*10).T,t,facecolors=vm,shading='flat',cmap='viridis',vmin=0,vmax=110)
    ax.plot([0,140,140,0,0],[0,0,8,8,0],ls='--',color=ink,lw=1)
    f.colorbar(field,cax=f.add_axes([.08,.302,.83,.04]),orientation='horizontal',extend='max')
    f.text(.065,.68,'Original outline in dashes    ·    displacement enlarged 10 times',fontsize=12)
    f.text(.065,.095,'Scale capped at 110 MPa. Local clamp stresses depend on the mesh.',size=12,color=muted)
    save(f,'stress','png')

def dimensions():
    f=page('Bracket dimensions','BR03    /    side view and mounting face    /    all dimensions in mm')
    ax=plain(f,[.025,.13,.595,.635],(-20,160),(-60,33),True)
    ax.add_patch(Rectangle((-8,-52),8,60,ec=ink,fc='#abc3cb'))
    ax.add_patch(Rectangle((0,0),140,8,ec=ink,fc=teal))
    dim(ax,(0,20),(140,20),'140',(0,0))
    ax.text(62,-17,'8 mm arm and flange',ha='center',color=muted)
    ax.text(58,-34,'Arm width 50 mm',ha='center',color=muted)
    ax=plain(f,[.61,.12,.36,.65],(-18,72),(-16,75),True)
    ax.add_patch(Rectangle((0,0),50,60,ec=ink,fc='#abc3cb'))
    for h in [16,40]:
        ax.add_patch(Circle((25,h),5.5,ec=ink,fc='white'))
        ax.plot([25,58],[h,h],lw=1,ls='--',color=muted)
    dim(ax,(-8,0),(-8,60),'60',(0,0),90)
    dim(ax,(0,68),(50,68),'50',(0,0))
    dim(ax,(59,16),(59,40),'24',(6,0),90)
    f.text(.058,.067,'Two Ø11 holes on the centreline, 16 and 40 mm above the bottom edge.',color=muted)
    save(f,'mount')
    f=page('Frame and rail dimensions','SK02    /    frame plan and rail cross section    /    all dimensions in mm')
    ax=plain(f,[.03,.13,.61,.63],(-158,1250),(-82,730),True)
    for y in [0,560]:ax.add_patch(Rectangle((0,y),1200,40,ec=ink,fc=teal))
    for x in [0,280,880,1160]:ax.add_patch(Rectangle((x,40),40,520,ec=ink,fc='#abc3cb'))
    dim(ax,(0,684),(1200,684),'1,200',(0,0))
    dim(ax,(-90,0),(-90,600),'600',(0,0),90)
    ax=plain(f,[.63,.15,.325,.61],(-23,70),(-10,103),True)
    ax.add_patch(Rectangle((0,0),40,80,ec=ink,fc=teal))
    ax.add_patch(Rectangle((4,4),32,72,ec=ink,fc=pale))
    dim(ax,(0,93),(40,93),'40',(0,0))
    dim(ax,(55,0),(55,80),'80',(0,0),90)
    f.text(.055,.068,'4 mm walls. Interior cross members are centred 300 and 900 mm from the left end.',color=muted,fontsize=11.5)
    save(f,'frame')

if __name__=='__main__':
    dimensions()
    duct()
    energy()
    structures()
