"""Move the TC2030 (J6) to its place in gen_pcb.py's coordinates and reroute only the signals around it. KiCad's python.
why: the TC2030-IDC-NL plug is 9.9 x 6.1 mm from about 9 mm above the board, so it needs room beside the 12.5 mm tall C4 and the UART plug.
Usage: move_j6.py X Y, then route_signals.py, then move_j6.py tidy."""
import os,sys,math
import pcbnew as P
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); MM=P.FromMM; b=P.LoadBoard('driver.kicad_pcb'); E=lambda v:v/1e6-30; V=lambda x,y:P.VECTOR2I(MM(x+30),MM(y+30))
PW={'+BATT','/SW1','/SW2','/LED1+','/LED2+','/LED1-','/LED2-'}; W=(18.3,95.2,28.0,100.7); isv=lambda t:t.Type()==P.PCB_VIA_T
if sys.argv[1]!='tidy':
    x,y=map(float,sys.argv[1:3]); b.FindFootprintByReference('J6').SetPosition(V(x,y)); old=[]
    for t in b.GetTracks():
        if t.GetNetname() in PW: continue
        s,e=t.GetStart(),t.GetEnd()
        if any(W[0]<E(s.x+(e.x-s.x)*k/40)<W[2] and W[1]<E(s.y+(e.y-s.y)*k/40)<W[3] for k in range(41)): old.append(t)
    print('removed',len(old)); [b.Delete(t) for t in old]
    g=b.FindNet('GND'); c=V(x+1.27,y+1.4); v=P.PCB_VIA(b); v.SetPosition(c); v.SetWidth(MM(.5)); v.SetDrill(MM(.3)); v.SetNet(g); b.Add(v)   # ground for pad 5
    t=P.PCB_TRACK(b); t.SetStart(V(x+1.27,y+.635)); t.SetEnd(c); t.SetWidth(MM(.25)); t.SetLayer(P.F_Cu); t.SetNet(g); b.Add(t)
else:
    gnd=b.FindNet('GND'); pads=[(p.GetNetname(),2 if p.GetAttribute() in(0,3) else 0,p.GetBoundingBox(),p.GetLocalClearance() or 0) for f in b.GetFootprints() for p in f.Pads()]
    n=0
    while True:   # drop loose ends left by the removed pieces
        T=list(b.GetTracks()); drop=[]
        near=[t for t in T if not isv(t) and t.GetNetname() not in PW|{'GND'} and W[0]-12<E(t.GetStart().x)<W[2]+12 and W[1]-14<E(t.GetStart().y)<W[3]+8]
        for t in near:
            for q in (t.GetStart(),t.GetEnd()):
                held=any(o is not t and o.GetNetname()==t.GetNetname() and (isv(o) or o.GetLayer()==t.GetLayer()) and o.HitTest(q) for o in T) or any(a==t.GetNetname() and (l==2 or t.GetLayer()==P.F_Cu) and B.Contains(q) for a,l,B,_ in pads)
                if not held: drop.append(t); break
        if not drop: break
        n+=len(drop); [b.Delete(t) for t in drop]
    T=list(b.GetTracks())
    def gap(x,y):   # copper gap from a point to anything that is not ground
        g=9
        for a,l,B,c in pads:
            if a!='GND': g=min(g,math.hypot(max(E(B.GetLeft())-x,x-E(B.GetRight()),0),max(E(B.GetTop())-y,y-E(B.GetBottom()),0))-max(0,c/1e6-.2))
        for t in T:
            s,e=t.GetStart(),t.GetEnd(); ax,ay,bx,by=E(s.x),E(s.y),E(e.x),E(e.y); dx,dy=bx-ax,by-ay; k=max(0,min(1,((x-ax)*dx+(y-ay)*dy)/((dx*dx+dy*dy) or 1))); d=math.hypot(x-ax-k*dx,y-ay-k*dy)
            if t.GetNetname()!='GND': g=min(g,d-(t.GetWidth(P.F_Cu) if isv(t) else t.GetWidth())/2e6)
            elif isv(t) and d<.7: return -1
        return g
    def via(x,y): v=P.PCB_VIA(b); v.SetPosition(V(x,y)); v.SetWidth(MM(.5)); v.SetDrill(MM(.3)); v.SetNet(gnd); b.Add(v); T.append(v)
    print('pruned',n)
    P.ZONE_FILLER(b).Fill(b.Zones()); Z=[[z.GetFilledPolysList(l) for z in b.Zones() if not z.GetIsRuleArea() and z.GetNetname()=='GND' and z.IsOnLayer(l)] for l in (P.F_Cu,P.B_Cu)]; m=0
    gp=[B for a,l,B,_ in pads if a=='GND']
    for j in range(int((W[3]-W[1])/.4)):
        for i in range(int((W[2]-W[0])/.4)):
            x,y=W[0]+i*.4,W[1]+j*.4
            if all(any(q.Contains(V(x+u*.3,y+w*.3)) for q in z) for z in Z for u,w in((0,0),(1,0),(-1,0),(0,1),(0,-1))) and gap(x,y)>=.45 and all(math.hypot(x-E(t.GetPosition().x),y-E(t.GetPosition().y))>1.1 for t in T if isv(t)) and not any(E(B.GetLeft())-.3<x<E(B.GetRight())+.3 and E(B.GetTop())-.3<y<E(B.GetBottom())+.3 for B in gp): via(x,y); m+=1
    print('stitching vias',m); P.ZONE_FILLER(b).Fill(b.Zones())
P.SaveBoard('driver.kicad_pcb',b)
