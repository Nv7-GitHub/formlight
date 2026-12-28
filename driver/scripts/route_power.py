"""Power copper, via fields, gate loops and Kelvin pairs. Run after gen_pcb.py, with KiCad's python.
Writes driver.kicad_pcb and build/keep.json (areas closed to the autorouter)."""
import os,json,sys
import pcbnew as P
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
j=json.load(open('driver.kicad_pro')); ns=j['net_settings']; d=ns['classes'][0]; d.update(clearance=.15,track_width=.2,via_diameter=.5,via_drill=.3)
ns['classes']=[d]+[dict(d,name='Supply',track_width=.35,priority=0)]; ns['classes'].append(dict(d,name='Power',priority=1)); ns['netclass_patterns']=[dict(pattern=n,netclass='Power') for n in ('GND','+BATT','/SW1','/SW2','/LED1+','/LED2+','/LED1-','/LED2-')]+[dict(pattern=n,netclass='Supply') for n in ('+5V','/VIN_5V','/SW_5V')]
json.dump(j,open('driver.kicad_pro','w'),indent=2)
b=P.LoadBoard('driver.kicad_pcb'); MM=P.FromMM; V=lambda x,y:P.VECTOR2I(MM(x+30),MM(y+30)); W,H=50,110.5
F,B,I1,I2=P.F_Cu,P.B_Cu,P.In1_Cu,P.In2_Cu; net=lambda n:b.FindNet(n); fp={f.GetReference():f for f in b.GetFootprints()}
YL=(30.4,70.15); FULL,THERM=P.ZONE_CONNECTION_FULL,P.ZONE_CONNECTION_THERMAL
bb=lambda p:[v/1e6-30 for v in (lambda q:(q.GetLeft(),q.GetTop(),q.GetRight(),q.GetBottom()))(p.GetBoundingBox())]
PADS=[(bb(p),p.GetNetname(),f.GetReference(),p) for f in b.GetFootprints() for p in f.Pads()]
KEEP=[]   # (layer, polygon) areas closed to the autorouter
def zone(n,l,pts,pr,clr=.25,keep=True,mt=.25,con=FULL,name=''):
    z=P.ZONE(b); z.SetLayer(l); z.SetNet(net(n)); o=z.Outline(); o.NewOutline(); [o.Append(V(*q)) for q in pts]
    z.SetAssignedPriority(pr); z.SetLocalClearance(MM(clr)); z.SetMinThickness(MM(mt)); z.SetPadConnection(con); z.SetThermalReliefGap(MM(.2)); z.SetThermalReliefSpokeWidth(MM(.3)); z.SetZoneName(name or n); z.SetIslandRemovalMode(P.ISLAND_REMOVAL_MODE_ALWAYS); b.Add(z)
    if keep: KEEP.append((l,pts))
def nopour(l,pts,tracks=False,vias=True):
    z=P.ZONE(b); z.SetIsRuleArea(True); z.SetLayer(l); z.SetDoNotAllowZoneFills(True); z.SetDoNotAllowTracks(tracks); z.SetDoNotAllowVias(vias); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False); o=z.Outline(); o.NewOutline(); [o.Append(V(*q)) for q in pts]; b.Add(z)
R=lambda x0,y0,x1,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
VIAS=[]; SEGS=[]; cnt={}
def via(n,x,y,d=.5,inpad=False,c=.2,h=.3):
    r=d/2
    if not(.3+r<=x<=W-.3-r and .3+r<=y<=H-.3-r): return False
    for (x0,y0,x1,y1),pn,ref,p in PADS:
        dx=max(x0-x,x-x1,0); dy=max(y0-y,y-y1,0); D=(dx*dx+dy*dy)**.5
        if pn==n:
            if not inpad and D<r+.05: return False
        elif D<r+c: return False
    for X,Y,N,DD in VIAS:
        D=((X-x)**2+(Y-y)**2)**.5
        if D<((d+DD)/2+.06 if N==n else r+DD/2+c)-1e-6: return False
    for n2,l,x0,y0,x1,y1,w in SEGS:
        if n2==n: continue
        t=max(0,min(1,((x-x0)*(x1-x0)+(y-y0)*(y1-y0))/max(1e-9,(x1-x0)**2+(y1-y0)**2))); D=((x-x0-t*(x1-x0))**2+(y-y0-t*(y1-y0))**2)**.5
        if D<r+w/2+c: return False
    v=P.PCB_VIA(b); v.SetPosition(V(x,y)); v.SetWidth(MM(d)); v.SetDrill(MM(h)); v.SetNet(net(n)); b.Add(v); VIAS.append((x,y,n,d)); return True
def clear(n,x0,y0,x1,y1,w,c=.16):   # track against foreign pads
    for i in range(41):
        x,y=x0+(x1-x0)*i/40,y0+(y1-y0)*i/40
        for (a0,b0,a1,b1),pn,ref,p in PADS:
            if pn!=n and (max(a0-x,x-a1,0)**2+max(b0-y,y-b1,0)**2)**.5<w/2+c: return False
    return True
def field(n,x0,y0,x1,y1,px,py=None,**k):
    py=py or px; nx=max(1,int((x1-x0)/px+1.001)); ny=max(1,int((y1-y0)/py+1.001)); ox=(x1-x0-(nx-1)*px)/2; oy=(y1-y0-(ny-1)*py)/2
    c=sum(via(n,x0+ox+i*px,y0+oy+q*py,**k) for i in range(nx) for q in range(ny)); cnt[n]=cnt.get(n,0)+c; return c
def hexa(n,x0,y0,x1,y1,p,**k):   # staggered rows
    c=0; q=0; y=y0
    while y<=y1+1e-6:
        x=x0+(p/2 if q%2 else 0)
        while x<=x1+1e-6: c+=via(n,x,y,**k); x+=p
        y+=p*.87; q+=1
    return c
def tr(n,pts,w=.2,l=F):
    for a,c in zip(pts,pts[1:]):
        t=P.PCB_TRACK(b); t.SetStart(V(*a)); t.SetEnd(V(*c)); t.SetWidth(MM(w)); t.SetLayer(l); t.SetNet(net(n)); b.Add(t); SEGS.append((n,l,*a,*c,w))
log=[]
for i,y in enumerate(YL):
    k=str(i+1); LP,LN,SW=f'/LED{k}+',f'/LED{k}-',f'/SW{k}'; Y=lambda *q:[(a,y+c) for a,c in q]
    # ---- critical tracks first, so via fields avoid them
    n1=f'GND{k}'; vcc=f'/VCC{k}'; hb=f'Net-(U{k}01-HB)'; bc=f'Net-(C{k}01-Pad1)'
    tr(vcc,Y((34.03,-.2),(34.05,-1.36),(34.1,-2.31),(34.1,-2.6),(33.25,-3.45),(32.78,-3.45)),.25)
    tr(n1,Y((33.52,-.2),(33.52,-.8),(33.1,-1.22),(33.1,-2.31)),.25); tr(n1,Y((33.1,-2.31),(30.9,-2.31),(30.6,-2.01),(30.6,-1.36)),.25)
    tr(hb,Y((36.3,.58),(38.0,.58),(38.33,.89)),.25); tr(SW,Y((36.3,-.2),(37.3,-.31),(38.3,-.31)),.3); tr(bc,Y((39.3,-.31),(39.97,.36),(39.97,.89)),.3)
    via(SW,38.3,y-1.1); tr(SW,Y((38.3,-1.1),(38.3,-.31)),.3); via(SW,31.15,y+2.9); tr(SW,Y((38.3,-1.1),(37.1,.1),(32.4,.1),(31.15,1.35),(31.15,2.9)),.3,B); tr(SW,Y((31.15,2.9),(32.1,3.6)),.5)
    # Kelvin pair: inner edges of the shunt to INA240 pins 2 and 3
    tr(LN,Y((38.1,-11.3),(38.1,-12.1),(37.6,-12.6),(37.3,-12.6),(36.9,-13),(36.9,-20.26),(36.6,-20.56),(35.82,-20.56)),.2)
    tr('GND',Y((37.8,-15.85),(37.5,-15.85),(37.25,-16.1),(37.25,-20.86),(36.9,-21.21),(35.82,-21.21)),.2)
    nopour(F,Y((34.7,-21.55),(37.5,-21.55),(37.5,-15.55),(37.2,-15.55),(37.2,-13.9),(39.3,-13.9),(39.3,-11.6),(37.2,-11.6),(36.68,-12.6),(36.68,-20.25),(34.7,-20.25)))
    # ---- GaN thermal vias in the PGND pads
    log.append(('PGND in-pad',k,field('GND',33.55,y+2.5,34.85,y+5.0,.65,.83,inpad=True)+field('GND',33.2,y+1.17,34.95,y+1.17,.85,inpad=True)))
    # ---- zones. Top
    zone(SW,F,Y((23.15,2.45),(30.9,2.45),(31.5,2.3),(32.75,2.3),(32.75,5.35),(31.2,6.2),(30.0,8.0),(23.15,8.0)),20)
    zone('+BATT',F,Y((35.45,2.3),(36.8,2.3),(36.8,1.85),(40.2,1.85),(40.2,9.0),(40.35,9.0),(40.35,13.25),(35.45,13.25)),21)
    zone(LN,F,Y((37.35,-11.35),(40.2,-11.35),(40.2,-13.4),(42.2,-13.4),(42.2,-22.75),(49.65,-22.75),(49.65,-9.2),(37.35,-9.2)),20)
    zone(LP,F,Y((22.7,-11.6),(30.0,-11.6),(31.2,-8.95),(49.65,-8.95),(49.65,6.5),(42.2,6.5),(42.2,-6.5),(40.3,-6.5),(40.3,-6.0),(30.05,-6.0),(30.05,-.7),(22.7,-.7)),19)
    # ---- bottom
    zone(LP,B,Y((22.7,-12.0),(49.65,-12.0),(49.65,6.5),(42.2,6.5),(42.2,-1.6),(32.0,-1.6),(30.5,-.6),(22.7,-.6)),20)
    zone('GND',B,Y((29.8,1.0),(31.0,1.0),(35.4,1.0),(35.4,9.05),(29.8,9.05)),21,con=FULL,name=f'GaN {k} heat')
    # ---- via fields
    log.append(('LED+ at inductor',k,field(LP,23.2,y-11.0,29.6,y-8.2,.8)+field(LP,23.2,y-2.2,29.6,y-1.1,.8)))
    log.append(('LED+ at terminal',k,field(LP,42.7,y-1.9,49.2,y+1.4,.8)+field(LP,46.05,y-6.4,46.05,y-2.6,.8)+field(LP,46.05,y+2.2,46.05,y+6,.8)))
    log.append(('VIN',k,field('+BATT',37.1,y+2.1,39.9,y+2.1,.56)+sum(field('+BATT',38.97+.486*c,y+2.66+.28*(c%2),38.97+.486*c,y+8.9,.56) for c in range(3))+field('+BATT',39.5,y+9.4,40.4,y+11.5,.95)+field('+BATT',37.6,y+12.15,40.2,y+12.95,.8)+field('+BATT',37.57,y+9.2,37.57,y+11.6,.8)+field('+BATT',37.1,y+2.66,37.1,y+9.7,.56)+sum(via('+BATT',35.9+.14*i,y+5.4+.14*j) for j in range(27) for i in range(30))))
    log.append(('PGND beside',k,field('GND',33.35,y+7.75,34.9,y+7.75,.75)+field('GND',23.6,y+8.65,34.4,y+8.65,.8)+field('GND',34.7,y+10.9,34.7,y+12.4,.8)+field('GND',33.0,y+6.1,33.35,y+9.8,.8)))
    log.append(('input cap GND',k,field('GND',41.95,y+2.4,41.95,y+11,.8)))
    log.append(('output cap GND',k,field('GND',30.4,y-4.2,40,y-4.2,.8)))
    log.append(('shunt GND',k,hexa('GND',37.8,y-20.8,41.9,y-17.9,.56)+hexa('GND',37.47,y-15.27,41.9,y-14.2,.56)+field('GND',41.95,y-17.5,41.95,y-15.6,.8)))
# ---- battery +: terminal, trunk, bulk, TVS
big=dict(d=.7,h=.4)
zone('+BATT',F,[(15.9,.4),(29.4,.4),(29.4,7.95),(29.0,8.1),(29.0,11.1),(26.5,11.1),(26.5,13.0),(22.9,13.0),(22.9,11.1),(19.3,11.1),(19.3,9.9),(13.3,9.9),(13.3,4.5),(15.9,4.5)],21)
log.append(('BATT+ terminal','',hexa('+BATT',13.65,4.85,16.0,9.6,.6)+hexa('+BATT',16.4,3.7,29.1,4.25,.84)+hexa('+BATT',21.2,.8,24.5,7.2,.72)+hexa('+BATT',16.4,7.85,28.9,9.5,.62)+hexa('+BATT',19.7,9.55,28.7,10.8,.72)))
log.append(('BATT- terminal','',field('GND',34.9,.9,38.1,7.2,.8,**big)+field('GND',30.0,3.95,34.2,3.95,.8,**big)+field('GND',38.8,3.95,42.0,3.95,.8,**big)+field('GND',30.0,7.88,42.6,7.88,.56)+field('GND',43.1,5.64,43.1,7.3,.55)+field('GND',43.66,7.3,44.3,7.3,.56)+sum(via('GND',x,7.15,inpad=True) for x in (30.15,30.75))))
zone('+BATT',F,[(35.45,43.4),(40.6,43.4),(42.3,43.75),(49.6,43.75),(49.6,46.9),(35.45,46.9)],22)
zone('+BATT',B,[(.4,6.6),(6.6,6.6),(6.6,.4),(43.4,.4),(43.4,6.6),(49.6,6.6),(49.6,57.7),(42,57.7),(42,84.6),(27,84.6),(27,94),(.4,94)],10,name='BATT+ trunk',keep=False)
KEEP+=[(B,R(.4,.4,43.4,17)),(B,R(.4,17,22.6,94)),(B,R(22.6,38.6,40.4,57.8)),(B,R(22.6,78.4,40.4,84.0)),(B,R(40.4,41.5,49.6,57.8))]+[(B,R(29.8,q+1.3,40.4,q+14)) for q in YL]+[(B,R(22.6,q+1.3,29.8,q+14)) for q in YL]
zone('+BATT',F,[(6.7,17.0),(18.6,17.0),(18.6,81.0),(18.6,92.9),(8.4,92.9),(8.4,81.0),(6.7,81)],15,name='BATT+ trunk top')
a=field('+BATT',36.0,44.0,43.4,46.6,.95); a+=field('+BATT',44.6,47.0,47.6,47.0,.8); a+=field('+BATT',43.9,44.2,43.9,46.4,.8); log.append(('BATT+ at TVS','',a))
a=field('+BATT',7.2,17.6,18.2,20.0,1.2)+field('+BATT',9.0,47.9,18.0,47.9,.9)+field('+BATT',9.0,52.6,18.0,52.6,.9)+field('+BATT',9.0,87.7,18.0,87.7,.9)+field('+BATT',9.0,92.3,18.0,92.3,.9); log.append(('trunk and bulk +','',a))
a=sum(field('GND',x0,yy,x1,yy,.8) for x0,x1 in((.7,4.6),(22.4,26.4)) for yy in(48.4,52.15,88.1,91.9)); log.append(('bulk -','',a)); field('GND',44.6,40.4,47.4,40.4,.8)
# 5 V supply: short wide copper
zone('/SW_5V',F,[(10.6,10.9),(16.4,10.9),(16.4,12.58),(15.5,12.58),(15.0,12.1),(12.3,12.1),(12.3,15.5),(10.6,15.5)],18,clr=.18,mt=.2,keep=False)
zone('/VIN_5V',F,[(12.7,14.1),(14.4,14.1),(14.4,15.5),(18.4,15.5),(19.9,14.2),(24.5,14.2),(24.5,15.0),(22.9,15.5),(22.9,16.5),(12.7,16.5)],18,clr=.18,mt=.2,keep=False)
zone('+5V',F,R(.4,13.6,8.5,15.5),17,clr=.18,mt=.2,keep=False)
zone('GND',F,R(.3,.3,W-.3,H-.3),0,clr=.2,keep=False,mt=.2,con=THERM,name='GND top'); zone('GND',B,R(.3,.3,W-.3,H-.3),0,clr=.2,keep=False,mt=.2,con=THERM,name='GND bottom')
u1=fp['U1'].GetPosition(); u1=(u1.x/1e6-30,u1.y/1e6-30); tr('GND',[(u1[0]-1.6,u1[1]+1),(u1[0]-.3,u1[1]+1)],.25); tr('GND',[(u1[0]+1.6,u1[1]-1),(u1[0]+.3,u1[1]-1)],.25)
for z in b.Zones():
    if z.GetZoneName()=='GND plane': z.SetLocalClearance(MM(.2)); z.SetPadConnection(FULL)
solid={'J1','J2','D1','C1','C2','C3','C4','U2'}|{f'{a}{k}{c}' for k in '12' for a,c in (('U','01'),('R','07'),('C','05'),('C','06'),('C','07'),('C','08'),('C','09'),('C','10'),('C','11'),('C','12'),('C','13'))}
for r in ('C30','J3','U1','J4','J5'):
    for p in fp[r].Pads(): p.SetLocalZoneConnection(FULL)
for r in solid:
    for p in fp[r].Pads(): p.SetLocalZoneConnection(FULL)
for p in fp['TH1'].Pads():
    if p.GetNetname()=='GND': p.SetLocalZoneConnection(FULL)   # solid copper to the GaN ground pour
assert via('GND',24.7,100.15); tr('GND',[(24.7,100.15),(24.7,101.3)],.3)   # J3 ground
# a via beside every small GND pad, away from its other pad
n=m=0
u=fp['U3'].GetPosition(); ux,uy=u.x/1e6-30,u.y/1e6-30   # MCU ground pins: straight inwards to a via under the chip
for p in fp['U3'].Pads():
    if p.GetNetname()=='GND':
        x,y=p.GetPosition().x/1e6-30,p.GetPosition().y/1e6-30; h=abs(x-ux)>abs(y-uy); X,Y=(x+(1.5 if x<ux else -1.5),y) if h else (x,y+(1.5 if y<uy else -1.5)); assert via('GND',X,Y); tr('GND',[(x,y),(X,Y)],.25)
c=fp['C32'].FindPadByNumber('2').GetPosition(); q=fp['U3'].FindPadByNumber('31').GetPosition(); c,q=(c.x/1e6-30,c.y/1e6-30),(q.x/1e6-30,q.y/1e6-30); tr('GND',[c,(q[0],c[1]-abs(q[0]-c[0])),q],.2)
c=fp['R20'].FindPadByNumber('2').GetPosition(); c=(c.x/1e6-30,c.y/1e6-30); assert via('GND',c[0]+.42,c[1]-.72,c=.16); tr('GND',[c,(c[0]+.42,c[1]-.72)],.2)
field('GND',ux-2.4,uy-2.4,ux+2.4,uy+2.4,1.6)
for (x0,y0,x1,y1),pn,ref,p in PADS:
    if pn!='GND' or ref in solid or (ref[0] in 'HJ' and ref!='J6') or ref in('U3','U1'): continue
    if ref in('U102','U202') and p.GetNumber()=='3': continue
    n+=1; cx,cy=(x0+x1)/2,(y0+y1)/2; c=fp[ref].GetPosition(); ox,oy=cx-(c.x/1e6-30),cy-(c.y/1e6-30); best=None
    cand=sorted(((X,Y) for e in (.33,.45,.6,.8,1.1,1.4,1.8) for X,Y in ((x0-e,cy),(x1+e,cy),(cx,y0-e),(cx,y1+e),(x0-e,y0-e*.6),(x1+e,y1+e*.6),(x1+e,y0-e*.6),(x0-e,y1+e*.6))),key=lambda q:((q[0]-cx)**2+(q[1]-cy)**2)**.5-.25*((q[0]-cx)*ox+(q[1]-cy)*oy)/max(.1,(ox*ox+oy*oy)**.5))
    for X,Y in cand:
        if clear('GND',cx,cy,X,Y,.25) and via('GND',X,Y,c=.16): tr('GND',[(cx,cy),(X,Y)],.25); m+=1; break
print('small GND pads',n,'with own via',m)
for t in log: print(*t)
P.ZONE_FILLER(b).Fill(b.Zones()); P.SaveBoard('driver.kicad_pcb',b)
json.dump([(l,q) for l,q in KEEP],open('build/keep.json','w'))
