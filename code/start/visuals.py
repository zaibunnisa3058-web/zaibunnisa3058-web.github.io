"""Postprocess OpenFOAM face fluxes into instantaneous streamlines and a study film."""
from analyse import *
import subprocess
import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt, tri, colors
from matplotlib.collections import LineCollection
from matplotlib.ticker import FuncFormatter
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import breadth_first_order
from PIL import Image
mpl.rcParams.update({'font.family':'DejaVu Sans','font.size':12,'axes.spines.right':False,'axes.spines.top':False,'axes.edgecolor':'#9cb6bf','axes.labelcolor':'#2e495d','xtick.color':'#345067','ytick.color':'#345067','xtick.major.size':0,'ytick.major.size':0,'text.color':'#102f48','svg.fonttype':'none'})
ink,muted,blue,gold,sea='#102e48','#476277','#17549b','#b36408','#007c7c'
run=ROOT/'a41'
N,Q,C,X,I=geometry(run)
levels=np.array([-.04,-.025,-.014,-.007,-.003,-.0012,0,.006,.020,.05,.095,.16,.24,.34,.46,.59,.74,.90,1.07])
cmap=colors.LinearSegmentedColormap.from_list('axial',[(0,'#792452'),(.035,'#ba3957'),(.081,'#ee8053'),(.13889,'#fef4d8'),(.22,'#d7f4ec'),(.42,'#8ad9cb'),(.64,'#21a9af'),(.84,'#117899'),(1.,'#163f6b')],N=512)
norm=colors.Normalize(-.25,1.55)
def edges():
    # Each outward face points to the right of its oriented bottom edge.
    root=run/'constant/polyMesh'
    pts=readlist((root/'points').read_text(),3)
    faces=readlist((root/'faces').read_text(),4,int,True)
    nf=int(re.search(r'ends\s*\{[^}]*startFace\s+(\d+)',(root/'boundary').read_text())[1])
    a=faces[:nf];b=np.roll(a,-1,axis=1)
    ok=(pts[a,2]==0)&(pts[b,2]==0)
    assert np.all(ok.sum(1)==1)
    ids={tuple(p):i for i,p in enumerate(N)}
    u,v=[np.array([ids[tuple(p)] for p in pts[g[ok],:2]]) for g in [a,b]]
    # Exact streamfunction differences on all in-plane faces. A spanning tree fixes the additive constant.
    matrix=coo_matrix((np.ones(len(u)),(u,v)),shape=(len(N),len(N))).tocsr()
    origin=ids[(.5,0.)]
    order,parent=breadth_first_order(matrix,origin,directed=False)
    assert len(order)==len(N)
    look={(i,j):(f,1) for f,(i,j) in enumerate(zip(u,v))}
    look.update({(j,i):(f,-1) for f,(i,j) in enumerate(zip(u,v))})
    route=[(i,parent[i],*look[parent[i],i]) for i in order[1:]]
    def psi(t):
        body=(run/f'{t:g}'/'phi').read_text()
        flux=np.concatenate([readlist(body,1).ravel()]+[readlist(body.split(k,1)[1],1).ravel() for k in ('inlet','outlet')])
        flow=np.pad(flux/.1,(0,len(u)-len(flux)))
        ans=np.zeros(len(N))
        for j,i,k,s in route:ans[j]=ans[i]+flow[k]*s
        assert np.max(abs(ans[v]-ans[u]-flow))<1e-7
        assert np.max(abs(ans[N[:,0]==-10]-N[N[:,0]==-10,1]))<1e-7
        return ans
    return psi

def draw_mesh():
    fig,axes=plt.subplots(1,2,figsize=(11,3.43),dpi=170)
    for ax,k,subtitle in zip(axes,['a41','b41'],['Astra grading','Control grading']):
        nodes,quads,centres,x,idx=geometry(ROOT/k)
        verts=nodes[quads[:,[0,1,2,3,0]]]
        for sign in [-1,1]:
            ax.add_collection(LineCollection(verts*[1,sign],lw=.33,colors='#11787c',alpha=.85))
        ax.add_patch(plt.Circle((0,0),.5,fc='white',ec=ink,lw=1.2))
        ax.text(0,.06,'D',ha='center',fontweight=700,color=ink,fontsize=12)
        ax.annotate('',(-.495,-.08),(.495,-.08),arrowprops=dict(arrowstyle='<->',color=ink))
        ax.set_aspect('equal');ax.set(xlim=(-.87,2.8),ylim=(-.86,.86),xticks=[0,1,2],yticks=[-.5,0,.5],xlabel='x / D',ylabel='y / D')
        ax.set_title(subtitle,loc='left',weight=700,pad=10)
        ax.tick_params(pad=7,labelsize=10)
    fig.tight_layout(w_pad=2)
    fig.savefig(OUT/'mesh.png')
    plt.close(fig)

def tecplot(t=12):
    uv=field(run/f'{t:g}')
    with open(OUT/'wake.dat','w') as f:
        f.write('TITLE="Cylinder start, Re 41, upper half, t* = '+str(t)+'"\nVARIABLES = "x_D" "y_D" "u_U" "v_U"\n')
        f.write(f'ZONE N={len(N)}, E={len(Q)}, DATAPACKING=BLOCK, ZONETYPE=FEQUADRILATERAL, VARLOCATION=([3-4]=CELLCENTERED)\n')
        for a in [N[:,0],N[:,1],uv[:,0],uv[:,1]]: np.savetxt(f,a,fmt='%.11g')
        np.savetxt(f,Q+1,fmt='%d')

def streammap(ax,uv,psi):
    # Area shading is piecewise constant on actual cells, contours are linear on split quads.
    select=(C[:,0]>-1.8)&(C[:,0]<4.4)&(C[:,1]<1.8)
    triangles=np.vstack([Q[select][:,[0,1,2]],Q[select][:,[0,2,3]]])
    for side in (1,-1):
        tr=tri.Triangulation(N[:,0],side*N[:,1],triangles if side==1 else triangles[:,::-1])
        ax.tripcolor(tr,facecolors=np.tile(uv[select,0],2),norm=norm,cmap=cmap,edgecolors='none',antialiased=False)
        ax.tricontour(tr,psi,levels=levels[levels>0],linewidths=.83,colors='white',alpha=.81)
        neg=levels[(levels<0)&(levels>psi.min())]
        if len(neg): ax.tricontour(tr,psi,levels=neg,linewidths=.88,colors='#6b213f',linestyles='solid')
    ax.add_patch(plt.Circle((0,0),.5,facecolor='white',edgecolor=ink,lw=1.1,zorder=4))
    ax.set_aspect('equal');ax.set_xlim(-1.2,3.85);ax.set_ylim(-1.175,1.175)
    ax.set_axis_off()

def render(short=False):
    psi=edges()
    sim=np.loadtxt(OUT/'a41.csv',skiprows=1,delimiter=',')
    other=np.loadtxt(OUT/'b41.csv',skiprows=1,delimiter=',')
    if not short:
        ff=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','20','-i','-','-an','-c:v','libx264','-threads','2','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',str(OUT/'start.mp4')],stdin=subprocess.PIPE)
    for i,(t,L,*_) in enumerate(sim):
        if short and t not in [1,4,12]:continue
        uv=field(run/f'{t:g}')
        traces=psi(t)
        fig=plt.figure(figsize=(12.8,7.2),dpi=100)
        def txt(x,y,s,sz=14,col=ink,weight='normal',**kw):fig.text(x,y,s,fontsize=sz,color=col,weight=weight,va='center',**kw)
        txt(.037,.936,'How the cylinder wake grows',24,ink,'bold')
        txt(.039,.869,'OpenFOAM    /    Re = 41    /    7% blockage    /    Astra mesh',13,muted)
        txt(.959,.922,f't* = {t:.1f}',22,sea,'bold',ha='right')
        ax=fig.add_axes([.038,.325,.594,.491])
        streammap(ax,uv,traces)
        ax.text(0,0,'D',ha='center',va='center',color=ink,weight='bold',size=16,zorder=6)
        if L>.002:
            ax.plot([.5,.5+L],[0,0],lw=3,color='white',zorder=7)
            ax.plot([.5,.5+L],[0,0],lw=1.6,color=ink,zorder=8)
            ax.scatter([.5+L],[0],s=54,color=ink,edgecolor='white',lw=1.5,zorder=9)
        if t==12:
            ext=ax.get_window_extent().transformed(fig.dpi_scale_trans.inverted())
            fig.savefig(OUT/'field.png',bbox_inches=ext,pad_inches=0,dpi=155)
        cax=fig.add_axes([.246,.268,.37,.021])
        fig.colorbar(mpl.cm.ScalarMappable(norm=norm,cmap=cmap),cax=cax,orientation='horizontal',ticks=[-.2,0,.5,1,1.5],extend='both')
        cax.tick_params(labelsize=11,pad=6)
        txt(.04,.273,'Axial velocity  u / U',13,ink,'bold')
        txt(.665,.798,'Wake length  L / D',16,ink,'bold')
        plot=fig.add_axes([.689,.337,.26,.398])
        plot.set(xlim=(0,12.55),ylim=(0,2.32),xticks=[0,3,6,9,12],yticks=[0,.5,1,1.5,2])
        plot.grid(axis='y',color='#d8e3e9',lw=1)
        plot.tick_params(pad=6,labelsize=11)
        plot.plot(sim[:i+1,0],sim[:i+1,1],color=sea,lw=2.6)
        plot.plot(t,L,'o',ms=8,mec='white',mfc=sea)
        mask=LAB[:,0]<=t
        plot.scatter(*LAB[mask].T,s=53,fc='#e99517',ec='#7d480f',zorder=6,lw=.75)
        txt(.818,.251,'Travel in diameters,  t*',12,muted,ha='center')
        for j,(s,c) in enumerate([('Astra mesh',sea),('Control mesh',blue),('Experiment',gold)]):
            x=.04+.217*j
            txt(x,.161,s,12,c,'bold')
            if j<2: val=f'{[L,other[i,1]][j]:.3f} D'
            else: val=f'{LAB[LAB[:,0]==t,1].item():.2f} D' if t in LAB[:,0] else 'No reading'
            txt(x,.104,val,18 if j<2 or t in LAB[:,0] else 13,ink,'bold' if j<2 or t in LAB[:,0] else 'normal')
        txt(.693,.157,'Gold dots    Published lengths',12,gold,'bold')
        txt(.693,.106,'Teal line     Astra calculation',12,sea,'bold')
        txt(.04,.031,'Coutanceau & Bouard (1977), Table 2     /     Instantaneous streamlines     /     Pauses at the nine readings',10.8,muted)
        fig.canvas.draw()
        rgb=np.asarray(fig.canvas.buffer_rgba())[:,:,:3].copy()
        if t in (1,4,12): Image.fromarray(rgb).save(OUT/f'frame{int(t)}.png')
        if t==12:Image.fromarray(rgb).save(OUT/'start.webp',quality=94)
        if not short:
            for j in range(2+20*int(t in LAB[:,0])):ff.stdin.write(rgb.tobytes())
        plt.close(fig)
    if not short:
        ff.stdin.close()
        assert ff.wait()==0

if __name__=='__main__':
    draw_mesh()
    tecplot()
    render('--test' in sys.argv)
