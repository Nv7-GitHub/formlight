"""DC voltage drop and loss of the power copper, solved on the filled zones of driver.kicad_pcb (0.2 mm grid, all layers, vias included).
Run with KiCad's python. Copper at 60 C, 46 V battery (worst case), 19 A per LED module. Writes build/current_*.png (current density)."""
import os,sys,json
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl, pcbnew as P
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
b=P.LoadBoard('driver.kicad_pcb'); W,H,g=50,110.5,.2; nx,ny=int(W/g),int(H/g+.5); rho=1.72e-8*(1+.0039*40)
LY=[P.F_Cu,P.In1_Cu,P.In2_Cu,P.B_Cu]; T=dict(zip(LY,(35e-6,15.2e-6,15.2e-6,35e-6))); GAP=(.2104e-3,1.065e-3,.2104e-3); VA=lambda t:np.pi*t.GetDrill()/1e9*20e-6; VIA={}   # via wall: 20 um plating
I=float(os.environ.get('ILED',19)); VB=float(os.environ.get('VBAT',46)); D=44/VB; IB=I*D
xs=(np.arange(nx)+.5)*g; ys=(np.arange(ny)+.5)*g; XX,YY=np.meshgrid(xs,ys)
def fill(poly):
    m=np.zeros((ny,nx),bool)
    for i in range(poly.OutlineCount()):
        rings=[poly.Outline(i)]+[poly.Hole(i,k) for k in range(poly.HoleCount(i))]
        for r in rings:
            q=np.array([(r.CPoint(k).x/1e6-30,r.CPoint(k).y/1e6-30) for k in range(r.PointCount())]); q2=np.roll(q,-1,0)
            for (x0,y0),(x1,y1) in zip(q,q2):
                if y0==y1: continue
                a,c=sorted((y0,y1)); j0=max(0,int(np.ceil(a/g-.5))); j1=min(ny-1,int(np.ceil(c/g-.5))-1)
                for j in range(j0,j1+1):
                    x=x0+(ys[j]-y0)/(y1-y0)*(x1-x0); m[j,max(0,int(np.ceil(x/g-.5))):]^=True
    return m
def box(p):
    B=p.GetBoundingBox(); return (XX>=B.GetLeft()/1e6-30)&(XX<=B.GetRight()/1e6-30)&(YY>=B.GetTop()/1e6-30)&(YY<=B.GetBottom()/1e6-30)
pads=lambda ref,n:[p for p in b.FindFootprintByReference(ref).Pads() if p.GetNumber()==n]
def solve(net,src,ref,label):
    """src: {(refdes,pad): amps into the copper}. ref: node used as 0 V."""
    M=[np.zeros((ny,nx),bool) for _ in LY]
    for z in b.Zones():
        if z.GetIsRuleArea() or z.GetNetname()!=net: continue
        for k,l in enumerate(LY):
            if z.IsOnLayer(l): M[k]|=fill(z.GetFilledPolysList(l))
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.GetNetname()==net and p.IsOnLayer(P.F_Cu): M[0]|=box(p)
    idx=-np.ones((4,ny,nx),int); m=np.array(M); N=m.sum(); idx[m]=np.arange(N); keys=list(src); tot=N+len(keys); r,c,v=[],[],[]
    def add(a,b_,G): r.extend((a,a*0+b_ if np.isscalar(b_) else b_)); c.extend((b_ if not np.isscalar(b_) else a*0+b_,a)); v.extend((G,G))
    for k,l in enumerate(LY):
        G=T[l]/rho
        for A,B_ in ((idx[k][:,:-1],idx[k][:,1:]),(idx[k][:-1],idx[k][1:])):
            o=(A>=0)&(B_>=0); add(A[o],B_[o],np.full(o.sum(),G))
    vl=[]
    for t in b.GetTracks():
        if t.Type()!=P.PCB_VIA_T or t.GetNetname()!=net: continue
        x,y=t.GetPosition().x/1e6-30,t.GetPosition().y/1e6-30; dd=np.hypot(XX-x,YY-y); ring=np.argwhere(dd<=.27); got=[]
        for k in range(4):
            q=[idx[k][j,i] for j,i in ring if idx[k][j,i]>=0]
            if q: got.append((k,q))
        for (k0,q0),(k1,q1) in zip(got,got[1:]):
            R=rho*sum(GAP[k0:k1])/VA(t); n=max(len(q0),len(q1)); q0=(q0*n)[:n]; q1=(q1*n)[:n]; add(np.array(q0),np.array(q1),np.full(n,1/R/n)); vl.append((q0,q1,1/R/n,x,y))
    rhs=np.zeros(tot)
    for i,k in enumerate(keys):
        q=np.unique(np.concatenate([idx[0][box(p)] for p in pads(*k)])); q=q[q>=0]; add(q,np.full(len(q),N+i),np.full(len(q),50.)); rhs[N+i]=src[k]
    r=np.concatenate(r);c=np.concatenate(c);v=np.concatenate(v); L=sp.coo_matrix((-v,(r,c)),shape=(tot,tot)).tocsr(); L=L-sp.diags(np.asarray(L.sum(1)).ravel())
    nc,lab=sp.csgraph.connected_components(L); g0=N+keys.index(ref); on=lab==lab[g0]; assert all(on[N+i] for i in range(len(keys))),(net,'not connected')
    on[g0]=False; V=np.zeros(tot); V[on]=sl.spsolve(L[on][:,on].tocsc(),rhs[on]); loss=float((rhs*V).sum())
    J=[]
    for k,l in enumerate(LY):
        U=np.where(m[k],V[np.where(m[k],idx[k],0)],np.nan); G=T[l]/rho
        gx=np.nan_to_num(np.diff(U,axis=1))*G/g; gy=np.nan_to_num(np.diff(U,axis=0))*G/g; a=np.zeros((ny,nx)); a[:,:-1]+=gx**2; a[:-1]+=gy**2; J.append(np.sqrt(a))
    iv=sorted((abs(sum((V[a]-V[c])*G for a,c in zip(q0,q1))),round(x,3),round(y,3)) for q0,q1,G,x,y in vl)
    VIA[net]=iv
    print(f'{label:26s} loss {loss:5.2f} W | '+', '.join(f'{k[0]} {V[N+i]*1e3:+.1f} mV' for i,k in enumerate(keys) if k!=ref)+f' vs {ref[0]} | hottest via {iv[-1] if iv else None}, vias {len(iv)} | 99.5% A/mm top {np.percentile(J[0][m[0]],99.5):.1f}'+(f' bottom {np.percentile(J[3][m[3]],99.5):.1f}' if m[3].any() else ''))
    return loss,J,V[N:]
tot=0; sumJ=[np.zeros((ny,nx)) for _ in LY]
runs=[('+BATT',{('J1','1'):2*IB,('U101','7'):-IB,('U201','7'):-IB},('J1','1'),'Battery +'),
 ('GND',{('J2','1'):-2*IB,('R107','2'):I,('R207','2'):I,('U101','6'):IB-I,('U201','6'):IB-I},('J2','1'),'Ground return')]
for k in '12': runs+=[(f'/SW{k}',{(f'U{k}01','5'):I,(f'L{k}01','1'):-I},(f'U{k}01','5'),f'Switch node {k}'),(f'/LED{k}+',{(f'L{k}01','2'):I,(f'J{k}01','1'):-I},(f'L{k}01','2'),f'LED{k} +'),(f'/LED{k}-',{(f'J{k}02','1'):I,(f'R{k}07','1'):-I},(f'J{k}02','1'),f'LED{k} -')]
print(f'{I} A per module, battery {VB} V, {2*IB:.1f} A from the battery')
for n,s,r,l in runs:
    q,J,_=solve(n,s,r,l); tot+=q; sumJ=[np.maximum(a,c) for a,c in zip(sumJ,J)]
print(f'total copper loss {tot:.2f} W of {2*I*44:.0f} W = {tot/(2*I*44)*100:.2f} %')
over={n:[v for v in iv if v[0]>1] for n,iv in VIA.items()}; json.dump(VIA,open('build/vias.json','w'),default=float)
print('vias over 1 A:',{n:len(o) for n,o in over.items() if o} or 'none')
try:
    from PIL import Image
    im=[]
    for a in sumJ:
        q=np.clip(a/12,0,1); c=np.stack([np.clip(3*q,0,1),np.clip(3*q-1,0,1),np.clip(3*q-2,0,1)],-1); c[a==0]=.12; im.append(c); im.append(np.ones((ny,8,3)))
    Image.fromarray((np.concatenate(im,1)*255).astype('uint8')).resize((int((4*nx+32)*1.5),int(ny*1.5))).save('build/current.png')
except ImportError: np.save('build/current.npy',np.array(sumJ))
