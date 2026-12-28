"""Route the signal nets with router.c, keeping them out of the power copper. Run after route_power.py with KiCad's python."""
import os,sys,json,subprocess
import pcbnew as P
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); MM=P.FromMM
PW={'GND','+BATT','/SW1','/SW2','/LED1+','/LED2+','/LED1-','/LED2-'}; YL=(30.4,70.15)
b=P.LoadBoard('driver.kicad_pcb'); E=lambda v:v/1e6-30; names={}; L=[]; nid=lambda n:names.setdefault(n,len(names)+1)
box=lambda B:(E(B.GetLeft()),E(B.GetTop()),E(B.GetRight()),E(B.GetBottom()))
terms=[]
for f in b.GetFootprints():
    for p in f.Pads():
        n=p.GetNetname(); q=box(p.GetBoundingBox()); l=2 if p.GetAttribute() in(P.PAD_ATTRIB_PTH,P.PAD_ATTRIB_NPTH) else 0
        sig=n and n not in PW and 'unconnected' not in n; i=nid(n if n else f'_{f.GetReference()}{p.GetNumber()}')
        x=max(0,p.GetLocalClearance()/1e6-.15) if p.GetLocalClearance() else 0
        L.append(('B',i,l,*q,x)); 
        if sig: (lambda s:terms.append([i,l,q[0]+s,q[1]+s,q[2]-s,q[3]-s]))(min(.25 if l==0 else .5,.3*min(q[2]-q[0],q[3]-q[1])))
for t in b.GetTracks():
    n=t.GetNetname(); i=nid(n); s,e=t.GetStart(),t.GetEnd()
    if t.Type()==P.PCB_VIA_T: L.append(('B',i,2,E(s.x),E(s.y),E(s.x),E(s.y),t.GetWidth(P.F_Cu)/2e6)); (n not in PW) and terms.append([i,2]+[E(s.x)-.05,E(s.y)-.05,E(s.x)+.05,E(s.y)+.05]); continue
    l=0 if t.GetLayer()==P.F_Cu else 1; k=max(1,int(((s.x-e.x)**2+(s.y-e.y)**2)**.5/5e4)); w=t.GetWidth()/2e6
    for a in range(k+1): x,y=E(s.x+(e.x-s.x)*a/k),E(s.y+(e.y-s.y)*a/k); L.append(('B',i,l,x,y,x,y,w)); (n not in PW and a in(0,k)) and terms.append([i,l,x-.03,y-.03,x+.03,y+.03,(id(t))])
# components already joined by fixed tracks
par=list(range(len(terms)))
def find(a):
    while par[a]!=a: a=par[a]
    return a
for a in range(len(terms)):
    for c in range(a):
        A,C=terms[a],terms[c]
        if A[0]!=C[0]: continue
        same=len(A)>6 and len(C)>6 and A[6]==C[6]
        if same or ((A[1]==C[1] or 2 in(A[1],C[1])) and A[2]<=C[4]+.05 and C[2]<=A[4]+.05 and A[3]<=C[5]+.05 and C[3]<=A[5]+.05): par[find(a)]=find(c)
for a,t in enumerate(terms): L.append(('T',*t[:6],find(a)))
# area costs: 999 = closed. Power copper on top is closed, on the bottom it may be crossed at a price
def bbx(q): return min(x for x,_ in q),min(y for _,y in q),max(x for x,_ in q),max(y for _,y in q)
for l,q in json.load(open('build/keep.json')):
    if l==P.B_Cu: L.append(('C',1,*bbx(q),8.))
def pip(x,y,q):
    c=False
    for (x0,y0),(x1,y1) in zip(q,q[1:]+q[:1]):
        if (y0>y)!=(y1>y) and x<(x1-x0)*(y-y0)/(y1-y0)+x0: c=not c
    return c
for l,q in json.load(open('build/keep.json')):
    if l==P.F_Cu:
        x0,y0,x1,y1=bbx(q); w={'trunk':6.}.get('trunk' if x0==6.7 else '',999.)
        for j in range(int(y0*10),int(y1*10)+1):
            r=[i for i in range(int(x0*10),int(x1*10)+1) if pip(i/10+.001,j/10+.001,q)]
            if r:
                s=r[0]
                for a,c in zip(r,r[1:]+[None]):
                    if c!=a+1: L.append(('C',0,s/10-.01,j/10-.01,a/10+.01,j/10+.01,w)); s=c
for y in YL: L+=[('C',0,32.8,y+5.2,35.5,y+13.8,999.),('C',0,34.4,y-21.9,37.55,y-11.3,999.),('C',0,37.5,y-15.5,39.7,y-11.3,999.),('C',1,29.8,y+1,35.4,y+9,40.),('C',0,22.1,y+1.45,31.6,y+9.05,60.),('C',0,36.5,y-1.0,40.6,y+.1,20.)]   # last two: 1 mm away from the switch node and the bootstrap
L+=[('C',1,17.5,78.4,40.4,84.3,999.),('C',1,35.5,71.6,40.7,84.3,999.),('C',1,35.5,31.8,40.7,44.6,999.),('C',1,22.6,44.6,40.4,57.8,25.),('C',1,6.6,.4,29.4,16,25.)]   # battery + feeds to each phase
L.append(('C',0,.3,17.4,6.35,80.,999.))   # left edge strip is ground; signals go under the inductors
L.append(('C',1,.4,.4,50,110,1.15))   # slight preference for the top layer
open('build/route.in','w').write('\n'.join(' '.join(map(str,q)) for q in L))
subprocess.run(['clang','-O2','-w','-o','build/router','scripts/router.c'],check=True)
ps=[subprocess.Popen(['build/router','build/route.in',str(k)],stdout=open(f'build/r{k}.out','w'),stderr=subprocess.PIPE,text=True) for k in range(1,9)]
res=[]
for k,p in enumerate(ps,1): e=p.communicate()[1].splitlines()[-1]; q=[float(x) for x in __import__('re').findall(r'[\d.]+',e)]; res.append((q[0],q[1],q[2],k)); print('seed',k,e)
best=min(res); print('using seed',best[3]); out=open(f'build/r{best[3]}.out').read(); inv={v:k for k,v in names.items()}
N=501*1106; paths={}; cur=[]
for ln in out.splitlines():
    n,v=ln.split(); n=int(n)
    if v=='E': paths[n]=cur; cur=[]
    else: cur.append(int(v))
V=lambda a:P.VECTOR2I(MM(round((a%N)%501*.1+30,3)),MM(round((a%N)//501*.1+30,3))); ns=nv=0
for n,p in paths.items():
    if not p: continue
    code=b.FindNet(inv[n]); segs=[]; prev=None; done=set()
    for a in p:
        if a<0:
            if a not in done: done.add(a); v=P.PCB_VIA(b); v.SetPosition(V(-a-1)); v.SetWidth(MM(.5)); v.SetDrill(MM(.3)); v.SetNet(code); b.Add(v); nv+=1
            prev_v=True; prev=None if prev is None else prev; continue
        if prev is not None and prev//N==a//N:
            d=((a%N)%501-(prev%N)%501,(a%N)//501-(prev%N)//501)
            if max(map(abs,d))==1:
                if segs and segs[-1][1]==prev and segs[-1][2]==d: segs[-1][1]=a
                else: segs.append([prev,a,d])
        prev=a
    for s,e,_ in segs:
        t=P.PCB_TRACK(b); t.SetStart(V(s)); t.SetEnd(V(e)); t.SetWidth(MM(.2)); t.SetLayer(P.F_Cu if s<N else P.B_Cu); t.SetNet(code); b.Add(t); ns+=1
print('signal segments',ns,'vias',nv); P.ZONE_FILLER(b).Fill(b.Zones()); P.SaveBoard('driver.kicad_pcb',b)
