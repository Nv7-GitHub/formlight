"""After finish.py: keep every power via at or under LIM amps. Solves the copper (copper_loss.py), then repacks the vias around each one
that is over with 0.5/0.3 mm vias at 0.56 mm spacing, and repeats. Signal routing is not touched. KiCad's python."""
import os,sys,math,json,random,subprocess
import pcbnew as P
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); MM=P.FromMM; E=lambda v:v/1e6-30; V=lambda x,y:P.VECTOR2I(MM(x+30),MM(y+30))
LIM=float(os.environ.get('LIM',1)); F,B,I1=P.F_Cu,P.B_Cu,P.In1_Cu; random.seed(1); fails={}
for it in range(40):
    r=subprocess.run([sys.executable,'scripts/copper_loss.py'],capture_output=True,text=True).stdout.splitlines(); assert any('total' in q for q in r),r; C=json.load(open('build/vias.json')); I={}
    for n,L in C.items():
        for a,x,y in L: I[n,x,y]=max(a,I.get((n,x,y),0))
    over=sorted(((a,*k) for k,a in I.items() if a>LIM),reverse=True); print(it,'over',{n:(sum(o[1]==n for o in over),round(max(o[0] for o in over if o[1]==n),2)) for n in {o[1] for o in over}},r[-2] if 'total' in r[-2] else r[-1],flush=True)
    if not over: break
    b=P.LoadBoard('driver.kicad_pcb'); PAD=[]
    for f in b.GetFootprints():
        for p in f.Pads(): q=p.GetBoundingBox(); PAD.append((E(q.GetLeft()),E(q.GetTop()),E(q.GetRight()),E(q.GetBottom()),p.GetNetname(),p.GetLocalClearance()/1e6 if p.GetLocalClearance() else 0))
    TR=[]; VI=[]
    for t in b.GetTracks():
        s,e=t.GetStart(),t.GetEnd()
        if t.Type()==P.PCB_VIA_T: VI.append([E(s.x),E(s.y),t.GetWidth(F)/2e6,t.GetDrill()/2e6,t.GetNetname(),t])
        else: TR.append((E(s.x),E(s.y),E(e.x),E(e.y),t.GetWidth()/2e6,t.GetNetname()))
    fill={}
    def inz(n,l,x,y):
        if (n,l) not in fill: fill[n,l]=[z.GetFilledPolysList(l) for z in b.Zones() if not z.GetIsRuleArea() and z.GetNetname()==n and z.IsOnLayer(l)]
        return any(q.Contains(V(x,y)) for q in fill[n,l])
    keepout=[z for z in b.Zones() if z.GetIsRuleArea() and z.GetDoNotAllowVias()]
    def dps(x,y,s):
        dx,dy=s[2]-s[0],s[3]-s[1]; t=max(0,min(1,((x-s[0])*dx+(y-s[1])*dy)/((dx*dx+dy*dy) or 1))); return math.hypot(x-s[0]-t*dx,y-s[1]-t*dy)
    def ok(x,y,n,rem):
        if not(.56<=x<=49.44 and .56<=y<=109.94): return False
        for a in PAD:
            d=math.hypot(max(a[0]-x,x-a[2],0),max(a[1]-y,y-a[3],0))
            if d<(.3 if a[4]==n else .25+max(.155,a[5])): return False
        for s in TR:
            if s[5]!=n and dps(x,y,s)<.25+s[4]+.155: return False
        for v in VI:
            if v[5] in rem: continue
            if math.hypot(x-v[0],y-v[1])<(max(v[3]+.15+.255,0) if v[4]==n else .25+v[2]+.205): return False
        return not any(z.Outline().Contains(V(x,y),-1,MM(.27)) for z in keepout) and inz(n,F,x,y) and inz(n,I1 if n=='GND' else B,x,y)
    used=[]
    for a,n,x,y in over:
        if any(math.hypot(x-u[0],y-u[1])<2.2 for u in used) or fails.get((n,round(x,1),round(y,1)),0)>3: continue
        R=.95+.25*fails.get((n,round(x,1),round(y,1)),0)
        old=[v for v in VI if v[4]==n and math.hypot(v[0]-x,v[1]-y)<=R and not any(s[5]==n and min(math.hypot(v[0]-s[0],v[1]-s[1]),math.hypot(v[0]-s[2],v[1]-s[3]))<.06 for s in TR)]; rem=[v[5] for v in old]
        g=[(x+i*.07,y+j*.07) for i in range(-int(R/.07),int(R/.07)+1) for j in range(-int(R/.07),int(R/.07)+1) if math.hypot(i,j)*.07<=R]; g=[q for q in g if ok(*q,n,rem)]; best=[]
        for t in range(400):
            an=random.random()*math.pi if t%4 else (t//4%2)*math.pi/2; h=[(q[0]*math.cos(an)+q[1]*math.sin(an),-q[0]*math.sin(an)+q[1]*math.cos(an),q) for q in g]; h.sort(key=lambda q:(round(q[0],2),q[1])); s=[]
            for _,_,q in h:
                if all(math.hypot(q[0]-w[0],q[1]-w[1])>=.56 for w in s): s.append(q)
            if len(s)>len(best): best=s
        k=(n,round(x,1),round(y,1))
        if len(best)<=len(old): fails[k]=fails.get(k,0)+1; continue
        for v in old: b.Remove(v[5]); VI.remove(v)
        for q in best:
            v=P.PCB_VIA(b); v.SetPosition(V(*q)); v.SetWidth(MM(.5)); v.SetDrill(MM(.3)); v.SetNet(b.FindNet(n)); b.Add(v); VI.append([*q,.25,.15,n,v])
        used.append((x,y))
    if not used and all(fails.get((n,round(x,1),round(y,1)),0)>3 for a,n,x,y in over): print('stuck',[(round(a,2),n,x,y) for a,n,x,y in over]); break
    if used: P.ZONE_FILLER(b).Fill(b.Zones()); P.SaveBoard('driver.kicad_pcb',b)
