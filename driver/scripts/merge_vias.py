"""After more_vias.py: where the router dropped two vias of one signal too close together (hole gap under 0.25 mm) with bottom traces on both,
replace the pair and the short top trace between them with one bottom trace. KiCad's python."""
import os,math
import pcbnew as P
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); b=P.LoadBoard('driver.kicad_pcb'); MM=P.FromMM; near=lambda a,c:math.hypot(a.x-c.x,a.y-c.y)<MM(.02)
T=[t for t in b.GetTracks()]; V=[t for t in T if t.Type()==P.PCB_VIA_T]; L=[t for t in T if t.Type()!=P.PCB_VIA_T]; POWER=('GND','+BATT','/SW1','/SW2','/LED1+','/LED2+','/LED1-','/LED2-'); dead=[]
for i,v in enumerate(V):
    for w in V[i+1:]:
        p,q=v.GetPosition(),w.GetPosition()
        if v.GetNetname()!=w.GetNetname() or v.GetNetname() in POWER or math.hypot(p.x-q.x,p.y-q.y)-(v.GetDrill()+w.GetDrill())/2>=MM(.25): continue
        N=[t for t in L if t.GetNetname()==v.GetNetname()]; on=lambda c,l:[t for t in N if t.GetLayer()==l and (near(t.GetStart(),c) or near(t.GetEnd(),c))]
        if not(on(p,P.B_Cu) and on(q,P.B_Cu)): print('left alone',v.GetNetname()); continue
        path=[]; c=p   # the top trace from one via to the other
        while not near(c,q):
            n=[t for t in on(c,P.F_Cu) if t not in path]
            if len(n)!=1: path=None; break
            path+=n; c=n[0].GetEnd() if near(n[0].GetStart(),c) else n[0].GetStart()
        if path is None: print('left alone',v.GetNetname()); continue
        t=P.PCB_TRACK(b); t.SetStart(p); t.SetEnd(q); t.SetWidth(path[0].GetWidth()); t.SetLayer(P.B_Cu); t.SetNet(v.GetNet()); b.Add(t); dead+=[v,w]+path; print('merged',v.GetNetname())
for t in dead: b.Delete(t)
b.Save('driver.kicad_pcb'); b=P.LoadBoard('driver.kicad_pcb'); P.ZONE_FILLER(b).Fill(b.Zones()); b.Save('driver.kicad_pcb')
