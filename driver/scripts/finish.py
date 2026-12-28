"""After routing: widen supply traces where there is room, connect left-over GND pads and islands, stitch ground. KiCad's python."""
import os,math
import pcbnew as P
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); MM=P.FromMM; b=P.LoadBoard('driver.kicad_pcb'); E=lambda v:v/1e6-30; V=lambda x,y:P.VECTOR2I(MM(x+30),MM(y+30))
F,B=P.F_Cu,P.B_Cu; gnd=b.FindNet('GND'); PAD=[]; SEG=[]
for f in b.GetFootprints():
    for p in f.Pads(): q=p.GetBoundingBox(); PAD.append((E(q.GetLeft()),E(q.GetTop()),E(q.GetRight()),E(q.GetBottom()),p.GetNetname(),2 if p.GetAttribute() in(0,3) else 0,p.GetLocalClearance()/1e6 if p.GetLocalClearance() else 0))
def rec(t):
    s,e=t.GetStart(),t.GetEnd(); v=t.Type()==P.PCB_VIA_T; return [E(s.x),E(s.y),E(e.x),E(e.y),(t.GetWidth(F) if v else t.GetWidth())/2e6,t.GetNetname(),2 if v else (0 if t.GetLayer()==F else 1),t]
SEG=[rec(t) for t in b.GetTracks()]
def dps(x,y,s):
    dx,dy=s[2]-s[0],s[3]-s[1]; t=max(0,min(1,((x-s[0])*dx+(y-s[1])*dy)/((dx*dx+dy*dy) or 1))); return math.hypot(x-s[0]-t*dx,y-s[1]-t*dy)
def ok(x,y,r,n,l,c):   # disc at x,y on layer l (2 = all)
    if not(.32+r<=x<=49.68-r and .32+r<=y<=110.18-r): return False
    for a in PAD:
        if a[4]!=n and (l==2 or a[5]==2 or a[5]==l) and math.hypot(max(a[0]-x,x-a[2],0),max(a[1]-y,y-a[3],0))<r+max(c,a[6]): return False
    return all(s[5]==n or (l!=2 and s[6]!=2 and s[6]!=l) or dps(x,y,s)>=r+s[4]+c for s in SEG)
def line(x0,y0,x1,y1,w,n,l,c=.16):
    k=max(2,int(math.hypot(x1-x0,y1-y0)/.08)); return all(ok(x0+(x1-x0)*i/k,y0+(y1-y0)*i/k,w/2,n,l,c) for i in range(k+1))
hole=lambda x,y:all(s[6]!=2 or math.hypot(x-s[0],y-s[1])>=.56 for s in SEG)
def via(x,y): v=P.PCB_VIA(b); v.SetPosition(V(x,y)); v.SetWidth(MM(.5)); v.SetDrill(MM(.3)); v.SetNet(gnd); b.Add(v); SEG.append(rec(v))
wid={}
for s in SEG:
    if s[6]!=2 and s[5] in('+5V','+3V3','/VIN_5V','/SW_5V','+3.3VA'):
        for w in (.6,.5,.4,.3):
            if w>2*s[4] and line(*s[:4],w,s[5],s[6]): s[7].SetWidth(MM(w)); s[4]=w/2; break
        L=math.hypot(s[2]-s[0],s[3]-s[1]); wid.setdefault(s[5],{}).setdefault(round(2*s[4],2),0); wid[s[5]][round(2*s[4],2)]+=L
print('supply trace length by width:',{k:{w:round(l) for w,l in sorted(v.items())} for k,v in wid.items()})
for s in [s for s in SEG if s[6]!=2 and math.hypot(s[2]-s[0],s[3]-s[1])<.16]:   # router stubs with a free end
    held=lambda x,y:any(o is not s and o[5]==s[5] and (o[6]==2 or s[6]==o[6]) and dps(x,y,o)<.03 for o in SEG) or any(a[4]==s[5] and a[0]<=x<=a[2] and a[1]<=y<=a[3] for a in PAD)
    if not(held(s[0],s[1]) and held(s[2],s[3])): b.Remove(s[7]); SEG.remove(s)
for y in (19,22.5,26,36,40,55,58.5,62,66,76):   # tie the left edge strip to ground so it fills
    for x in (3.4,2.4,4.4,1.4,5.4):
        if hole(x,y) and ok(x,y,.25,'GND',2,.2): via(x,y); break
P.ZONE_FILLER(b).Fill(b.Zones())
Z={l:[z.GetFilledPolysList(l) for z in b.Zones() if not z.GetIsRuleArea() and z.GetNetname()=='GND' and z.IsOnLayer(l)] for l in (F,B,P.In1_Cu)}
hit=lambda l,x,y,m=0:any(q.Contains(V(x,y),-1,m) for q in Z[l])
# stitch where both outer layers are ground
n=0
for j in range(int(110/1.3)):
    for i in range(int(50/1.3)):
        x,y=.9+i*1.3+(j%2)*.65,.9+j*1.3
        if hit(F,x,y) and hit(B,x,y) and hole(x,y) and ok(x,y,.25,'GND',2,.2) and all(hit(F,x+a,y+c) for a,c in((.25,0),(-.25,0),(0,.25),(0,-.25))) and all(math.hypot(x-s[0],y-s[1])>1.0 for s in SEG if s[6]==2) and not any(a[4]=='GND' and a[5]==0 and a[0]-.27<x<a[2]+.27 and a[1]-.27<y<a[3]+.27 for a in PAD): via(x,y); n+=1
# big empty ground areas over battery copper: one via at least every 2.5 mm, farthest spots first
G=[(s[0],s[1]) for s in SEG if s[6]==2 and s[5]=='GND']+[((a[0]+a[2])/2,(a[1]+a[3])/2) for a in PAD if a[5]==2 and a[4]=='GND']; far=0
C=[(x,y) for x in (.7+.4*i for i in range(122)) for y in (.7+.4*j for j in range(273)) if all(hit(F,x+a,y+c) for a,c in((0,0),(.35,0),(-.35,0),(0,.35),(0,-.35))) and hole(x,y) and ok(x,y,.25,'GND',2,.2)]
D=[min(math.hypot(x-a,y-c) for a,c in G) for x,y in C]
while D and max(D)>2.5:
    i=D.index(max(D)); x,y=C[i]; via(x,y); far+=1; D=[min(d,math.hypot(x-a,y-c)) for d,(a,c) in zip(D,C)]
print('extra stitching in open ground',far)
# islands of top or bottom ground without any via or through hole
m=0; bad=[]
for l in (F,B):
    for q in Z[l]:
        for k in range(q.OutlineCount()):
            o=P.SHAPE_POLY_SET(); o.AddOutline(q.Outline(k)); 
            for h in range(q.HoleCount(k)): o.AddHole(q.Hole(k,h))
            if any(s[6]==2 and s[5]=='GND' and o.Contains(V(s[0],s[1])) for s in SEG) or any(a[5]==2 and a[4]=='GND' and o.Contains(V((a[0]+a[2])/2,(a[1]+a[3])/2),-1,MM(.5)) for a in PAD): continue
            bx=o.BBox(); x0,y0,x1,y1=E(bx.GetLeft()),E(bx.GetTop()),E(bx.GetRight()),E(bx.GetBottom()); done=False; y=y0
            while y<=y1 and not done:
                x=x0
                while x<=x1:
                    if o.Contains(V(x,y)) and hole(x,y) and ok(x,y,.25,'GND',2,.155) and not any(a[4]=='GND' and a[5]==0 and a[0]-.27<x<a[2]+.27 and a[1]-.27<y<a[3]+.27 for a in PAD): via(x,y); m+=1; done=True; break
                    x+=.1
                y+=.1
            if not done: bad.append((b.GetLayerName(l),round((x0+x1)/2,1),round((y0+y1)/2,1),round(o.Area()/1e12,2)))
# pads still without ground
for f in b.GetFootprints():
    if f.GetReference() not in('R20','C32','C30','C36','C37','C39','R2'): continue
    for p in f.Pads():
        if p.GetNetname()!='GND': continue
        x,y=E(p.GetPosition().x),E(p.GetPosition().y)
        if any(s[5]=='GND' and s[6]==0 and min(math.hypot(x-s[0],y-s[1]),math.hypot(x-s[2],y-s[3]))<.05 for s in SEG): continue
        best=None
        for r in [i*.1 for i in range(5,32)]:
            for a in range(0,360,10):
                X,Y=x+r*math.cos(math.radians(a)),y+r*math.sin(math.radians(a))
                near=[s for s in SEG if s[6]==2 and s[5]=='GND' and math.hypot(X-s[0],Y-s[1])<.12]
                if near: X,Y=near[0][0],near[0][1]
                elif not(ok(X,Y,.25,'GND',2,.155) and hole(X,Y) and not any(q[4]=='GND' and q[5]==0 and q[0]-.27<X<q[2]+.27 and q[1]-.27<Y<q[3]+.27 for q in PAD)): continue
                if line(x,y,X,Y,.2,'GND',0,.155): best=(X,Y,bool(near)); break
            if best: break
        if best:
            if not best[2]: via(*best[:2])
            t=P.PCB_TRACK(b); t.SetStart(V(x,y)); t.SetEnd(V(*best[:2])); t.SetWidth(MM(.2)); t.SetLayer(F); t.SetNet(gnd); b.Add(t); SEG.append(rec(t))
        print(f.GetReference(),'ground tie',best)
print('stitching vias',n,'island vias',m,'islands left',bad); P.ZONE_FILLER(b).Fill(b.Zones()); P.SaveBoard('driver.kicad_pcb',b)
