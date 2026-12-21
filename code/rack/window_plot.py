"""Plot the verified DC01 bounds. Read window.csv in the rack directory."""
from pathlib import Path
import numpy as np
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator, StrMethodFormatter
from PIL import Image

root=Path(__file__).resolve().parent
ink,dim,teal,blue,rust='#102c43','#435e70','#006e68','#235aaa','#a4381e'
mpl.rcParams.update({'font.family':'DejaVu Sans','text.color':ink,'axes.labelcolor':ink,
   'xtick.color':dim,'ytick.color':dim,'axes.spines.top':False,'axes.spines.right':False,
   'axes.edgecolor':'#98afb9','font.size':15,'axes.labelsize':16})
def data(bound=.02):
    rows=np.loadtxt(root/'window.csv',delimiter=',',skiprows=1)
    w=rows[rows[:,1]==bound]
    assert len(w)==121 and np.allclose(w[:,0],np.arange(121)/40)
    assert (w[:,5]==(w[:,3]<=w[:,4])).all()
    return w

def chart(w, movie=False):
    fig=plt.figure(figsize=(12,6.75) if movie else (12,8),dpi=96 if movie else 150,facecolor='white')
    ax=fig.add_axes((.094,.235,.528,.508) if movie else (.096,.227,.524,.503))
    x,lo,hi=w[:,0],w[:,3],w[:,4]
    ax.set_axisbelow(True)
    ax.grid(axis='y',color='#d3dfe4',lw=.85)
    ax.set(xlim=(0,2.5),ylim=(598,626))
    ax.yaxis.set_major_locator(MultipleLocator(5))
    ax.xaxis.set_major_locator(MultipleLocator(.5))
    ax.xaxis.set_major_formatter(StrMethodFormatter('{x:g}'))
    ax.tick_params(length=0,pad=7)
    ax.set_xlabel('Spread in passage pressure drops (Pa)',labelpad=10)
    ax.set_title('Total flow command (mL/min)',loc='left',fontsize=16,weight='bold',pad=14)
    ax.fill_between(x,lo,hi,where=hi>=lo,interpolate=True,color='#bce8dd')
    ax.plot(x,lo,color=teal,lw=2.8)
    ax.plot(x,hi,color=blue,lw=2.8)
    ax.axhline(612,color=ink,lw=1.5,dashes=(5,4))
    if not movie: ax.text(2.47,612.7,'612',ha='right',size=13,weight='bold')
    ax.text(.12,610.6,'Pass',va='center',weight='bold',color=teal,size=14)
    if not movie: ax.text(1.86,602,'No overlap',ha='center',color=rust,size=13,weight='bold')
    return fig,ax

def label(fig,x,y,txt,size,colour=ink,bold=False):
    fig.text(x,y,txt,fontsize=size,color=colour,weight='bold' if bold else 'normal',va='center')

def save():
    w=data()
    r=w[40]
    assert r[0]==1 and r[5]==1
    fig,ax=chart(w)
    label(fig,.05,.946,'DC01   /   SERVER COLD PLATE                                      SIX PARALLEL PASSAGES',13,teal,True)
    label(fig,.05,.874,'How much room is there to adjust the flow?',25,ink,True)
    ax.vlines(1,598,r[4],color=dim,linestyles='dotted',lw=1.75)
    ax.scatter([1,1],[r[3],r[4]],color=[teal,blue],edgecolor='white',s=86,zorder=5)
    ax.scatter([1],[612],s=47,c=ink,zorder=6)
    label(fig,.675,.765,'At a spread of 1 Pa',16,ink,True)
    label(fig,.675,.687,'Upper limit from pressure',13,blue,True)
    label(fig,.675,.628,f'{r[4]:.2f} mL/min',21,blue,True)
    label(fig,.675,.54,'Lower limit from flow',13,teal,True)
    label(fig,.675,.481,f'{r[3]:.2f} mL/min',21,teal,True)
    label(fig,.675,.378,'At a 612 mL/min command',13,ink,True)
    label(fig,.675,.314,f'Lowest flow     {r[10]:.2f} mL/min',13)
    label(fig,.675,.261,f'Highest loss    {r[11]:.2f} Pa',13)
    label(fig,.05,.087,'Limits per passage   •   At least 95 mL/min and at most 60 Pa of straight channel loss.',13,ink,True)
    label(fig,.05,.036,'Calculated bounds   /   Revision B   /   Flow error ±3 mL/min   /   Viscosity ±2% about 0.890 mPa·s',12,dim)
    fig.savefig(root/'window.png',metadata={'Software':'Matplotlib'})
    plt.close(fig)

def movie():
    """Generate independent steady cases at 0.025 Pa intervals, pausing at 1 and 2 Pa."""
    import films as F
    w=data()
    fig,ax=chart(w,True)
    label(fig,.04,.937,'Can one flow setting meet both limits?',22,ink,True)
    label(fig,.72,.934,'Static pressure sweep',15,teal,True)
    label(fig,.043,.083,'Green line   /   95 mL/min minimum flow',13,teal,True)
    label(fig,.513,.083,'Blue line   /   60 Pa maximum loss',13,blue,True)
    label(fig,.043,.034,'Revision B    •    Flow error ±3 mL/min    •    Viscosity ±2%    •    Straight passages only',12,dim)
    fig.canvas.draw()
    backdrop=Image.fromarray(np.asarray(fig.canvas.buffer_rgba())).convert('RGB')
    assert backdrop.size==(F.W,F.H)
    def xy(x,y):
        i,j=ax.transData.transform((x,y))
        return i,F.H-j
    for j in list(range(41))+[40]*35+list(range(41,81))+[80]*30+list(range(81,101))+[100]*12:
        D,_,_,lo,hi,ok,*_=w[j]
        q,p=w[j,-2:]
        F.im=backdrop.copy()
        F.d=F.ImageDraw.Draw(F.im)
        F.line([xy(D,598),xy(D,626)],'#708496',2)
        for v,col in [(hi,blue),(lo,teal),(612,ink)]:
            x,y=xy(D,v)
            F.d.ellipse((x-6,y-6,x+6,y+6),fill=col,outline='white',width=2)
        x=756
        F.txt(x,128,f'Spread   {D:.3f} Pa',24,ink,True)
        F.txt(x,185,'Allowable command (mL/min)',20,dim)
        F.txt(x,220,f'{lo:.2f} to {hi:.2f}' if ok else 'No overlap',27,teal if ok else rust,True)
        F.line([(x,285),(1100,285)])
        F.txt(x,311,'At 612 mL/min',22,ink,True)
        F.txt(x,360,f'Lowest flow   {q:.2f} mL/min',20,ink if q>=95 else rust)
        F.txt(x,399,f'Highest loss   {p:.2f} Pa',20,ink if p<=60 else rust)
        F.txt(x,451,('Both limits met' if lo<=612<=hi else 'Outside limits'),23,teal if lo<=612<=hi else rust,True)
        yield F.im
    plt.close(fig)

if __name__=='__main__':
    save()
