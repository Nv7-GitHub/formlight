"""Coupled copper-drop + steady thermal model on the real copper. usage: simulate.py [grid] [water-side C] [amps] [dry rim mm]
Uses the curves digitised from the OSRAM datasheet v1.1. Assumes 100 um / 1 W/mK insulation, all LED heat via the cathode pad."""
import json,sys,numpy as np,scipy.sparse as sp,pyamg
from shapely import contains_xy
from shapely.geometry import Polygon
from common import *
a=[float(v) for v in sys.argv[1:]]+[None]*4
D=a[0] or .2; TB=a[1] if a[1] is not None else 40.; IM=a[2] or 17.5; RIM=a[3] if a[3] is not None else WET
N,NY=round(B/D),round(BH/D); n=N*NY; TCU,KCU,KAL,HAL,TD,KD=35e-6,390.,138.,1.5e-3,1e-4,1.
c=(np.arange(N)+.5)*D; X,Y=np.meshgrid(c,c[:NY]); lab=np.full((NY,N),-1)
cu=json.load(open('build/copper.json')); names=[]
for nm,p in cu:
    if nm not in names: names.append(nm)
    P=Polygon(p); x0,y0,x1,y1=P.bounds; i,j=np.searchsorted(c,[x0,x1]); e,f=np.searchsorted(c,[y0,y1])
    lab[e:f,i:j][contains_xy(P,X[e:f,i:j],Y[e:f,i:j])]=names.index(nm)
for x,y in HOLES: lab[(X-x)**2+(Y-y)**2<HKO**2]=-1
for x,y in FIDS: lab[(X-x)**2+(Y-y)**2<1.25**2]=-1
hole=np.zeros_like(lab,bool)
for x,y in HOLES: hole|=(X-x)**2+(Y-y)**2<1.1**2
ix=np.arange(n).reshape(NY,N); sh=(lab[:,1:]==lab[:,:-1])&(lab[:,1:]>=0); sv=(lab[1:]==lab[:-1])&(lab[1:]>=0)
def cells(b,l):
    i,j=np.searchsorted(c,[b[0],b[2]]); e,f=np.searchsorted(c,[b[1],b[3]]); m=ix[e:f,i:j]; return m[lab[e:f,i:j]==l]
def rot(b,x,y,r):
    q={0:lambda u,v:(u,v),180:lambda u,v:(-u,-v),270:lambda u,v:(-v,u)}[r]; (u0,v0),(u1,v1)=q(b[0],b[1]),q(b[2],b[3])
    return (x+min(u0,u1),y+min(v0,v1),x+max(u0,u1),y+max(v0,v1))
li={v:k for k,v in enumerate(names)}; L=leds(); led={}
for ref,s,i,x,y,r in L:
    k=li[NEG] if i==SER-1 else li[f'D{s*SER+i+1}.1']; an=li[POS] if i==0 else li[f'D{s*SER+i}.1']
    led[s,i]=(cells(rot((-1.8,-1.1,.13,1.1),x,y,r),k),cells(rot((.83,-1.1,1.8,1.1),x,y,r),an))
assert all(len(p) and len(q) for p,q in led.values())
RS=1.72e-8*(1+.0039*50)/TCU
def solver(l,term):
    m=np.flatnonzero(lab.ravel()==l); r=-np.ones(n,int); r[m]=np.arange(len(m)); g=1/RS; h=sh&(lab[:,1:]==l); v=sv&(lab[1:]==l)
    i=np.r_[r[ix[:,1:][h]],r[ix[1:][v]]]; j=np.r_[r[ix[:,:-1][h]],r[ix[:-1][v]]]
    A=sp.coo_matrix((np.full(len(i),-g),(i,j)),(len(m),)*2).tocsr(); A=A+A.T; d=-np.asarray(A.sum(1)).ravel()
    lone=d==0; d[lone]=1; d[r[term]]+=1e5; ml=pyamg.ruge_stuben_solver((A+sp.diags(d)).tocsr())
    def f(q): o=np.full(n,np.nan); o[m]=ml.solve(q[m],tol=1e-10,accel='cg'); return o
    return f
def term(J,l): return np.concatenate([cells((J['x']+u-1.5,J['y']+v-2,J['x']+u+1.5,J['y']+v+2),l) for u in(-2.05,2.05) for v in(-3.93,3.93)])
sn,spl=solver(li[NEG],term(J1,li[NEG])),solver(li[POS],term(J2,li[POS]))
fI=lambda I:np.interp(I,[.1,.12,.14,.15,.16,.17,.18,.19,.2],[.686,.815,.938,1,1.058,1.117,1.175,1.235,1.293])
fT=lambda T:np.interp(T,[0,25,50,60,70,80,90,105,125],[1.027,1,.966,.95,.934,.917,.901,.873,.833])
VI=lambda I:np.interp(I,[.1,.121,.139,.1576,.176,.1853,.1946,.21],[5.88,6.0,6.1,6.2,6.3,6.35,6.4,6.48])+.03
VT=lambda T:np.interp(T,[0,25,50,70,80,90,105,125],[.08,0,-.055,-.087,-.103,-.118,-.138,-.16]); RTH=12/(1-.503)
NZ=3; dz=HAL/NZ; nt=n*(NZ+1); A_=D*D*1e-6; al=~hole; pr=[]
lk=lambda i,j,g:pr.append((np.r_[i,j],np.r_[j,i],np.full(2*len(i),-g)))
lk(ix[:,1:][sh],ix[:,:-1][sh],KCU*TCU); lk(ix[1:][sv],ix[:-1][sv],KCU*TCU); t=np.flatnonzero((lab>=0).ravel()); lk(t,t+n,A_/(TD/KD+dz/2/KAL))
ah=al[:,1:]&al[:,:-1]; av=al[1:]&al[:-1]
for z in range(1,NZ+1):
    lk(ix[:,1:][ah]+z*n,ix[:,:-1][ah]+z*n,KAL*dz); lk(ix[1:][av]+z*n,ix[:-1][av]+z*n,KAL*dz)
    if z<NZ: lk(ix[al]+z*n,ix[al]+(z+1)*n,KAL*A_/dz)
i,j,g=(np.concatenate(p) for p in zip(*pr)); M=sp.coo_matrix((g,(i,j)),(nt,nt)).tocsr(); dg=-np.asarray(M.sum(1)).ravel()
R=max(RING['r']-.75-.25,0); dx=np.maximum(RIM+R-np.minimum(X,B-X),0); dy=np.maximum(RIM+R-np.minimum(Y,BH-Y),0)
wet=al&(np.minimum(np.minimum(X,B-X),np.minimum(Y,BH-Y))>=RIM)&(np.hypot(dx,dy)<=R if RIM else True)
bk=np.zeros(nt); bk[ix[wet]+NZ*n]=KAL*A_/(dz/2); act=np.flatnonzero(dg+bk>1e-12); M=(M+sp.diags(dg+bk))[act][:,act].tocsr(); ml=pyamg.smoothed_aggregation_solver(M)
def joule(V):
    V=V.reshape(NY,N); return np.nansum(np.where(sh,(V[:,1:]-V[:,:-1])**2,0))/RS+np.nansum(np.where(sv,(V[1:]-V[:-1])**2,0))/RS
I=np.full(S,IM/S); Tj=np.full((S,SER),80.); x=None
for it in range(7):
    q=np.zeros(n); p=np.zeros(n)
    for s in range(S): k=led[s,SER-1][0]; q[k]+=I[s]/len(k); k=led[s,0][1]; p[k]-=I[s]/len(k)
    Vn,Vp=sn(q),spl(p); off=np.array([np.nanmean(Vn[led[s,SER-1][0]])-np.nanmean(Vp[led[s,0][1]]) for s in range(S)])
    vs=off+(VI(I)[:,None]+VT(Tj)).sum(1); In=I+(vs.mean()-vs)/(SER*5.4); In*=IM/In.sum(); I=(I+In)/2 if it<3 else In
    heat=(VI(I)[:,None]+VT(Tj))*I[:,None]-.503*.15*6.19*fI(I)[:,None]*fT(Tj); Q=np.zeros(nt)
    for (s,i_),(k,_) in led.items(): Q[k]+=heat[s,i_]/len(k)
    x=ml.solve(Q[act],x0=x,tol=1e-8,accel='cg'); T=np.full(nt,np.nan); T[act]=x; T+=TB
    Ts=np.array([[T[led[s,i_][0]].mean() for i_ in range(SER)] for s in range(S)]); Tj=Ts+RTH*heat
F=lambda b:(b*fI(I)[:,None]*fT(Tj)).sum()
print(f'grid {D}, wet back {TB} C, {IM} A, dry rim {RIM:.2f} mm (one module)')
print('terminal V %.2f, power %.0f W, copper loss %.1f W, LED heat %.0f W'%(vs.mean(),vs.mean()*IM,joule(Vn)+joule(Vp),heat.sum()))
print('drop: worst - %.0f mV, worst + %.0f mV, per-string total %.0f..%.0f mV'%(1e3*np.nanmax(Vn),-1e3*np.nanmin(Vp),1e3*off.min(),1e3*off.max()))
print('string mA min %.1f mean %.1f max %.1f (string %d) spread %+.1f/%+.1f %%'%(1e3*I.min(),1e3*I.mean(),1e3*I.max(),I.argmax(),100*(I.min()/I.mean()-1),100*(I.max()/I.mean()-1)))
print('solder C mean %.1f max %.1f | junction mean %.1f max %.1f, hottest %s'%(Ts.mean(),Ts.max(),Tj.mean(),Tj.max(),max((Tj[s,i],r,round(x_,1),round(y_,1)) for r,s,i,x_,y_,_ in L)))
k=li[NEG]; print('lumens: 160 lm bin %.0f, 167.5 lm %.0f'%(F(160),F(167.5)))
