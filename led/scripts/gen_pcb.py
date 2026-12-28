"""Build led.kicad_pcb with KiCad's own python."""
import json,re,os,sys
sys.path.insert(0,'scripts')
import pcbnew as P
from common import *
MM=P.FromMM; OX=OY=20.0; V=lambda x,y:P.VECTOR2I(MM(x+OX),MM(y+OY))
net=open('build/led.net').read(); pin={}; names=[]
for blk in re.split(r'\n\t\t\(net\n',net)[1:]:
    n=re.search(r'\(name "([^"]*)"',blk).group(1); names.append(n)
    for r,p in re.findall(r'\(ref "([^"]*)"\)\s*\(pin "([^"]*)"',blk): pin[r+'.'+p]=n
b=P.NewBoard('led.kicad_pcb'); b.SetCopperLayerCount(2); nets={}
for n in names: nets[n]=P.NETINFO_ITEM(b,n); b.Add(nets[n])
lib=os.path.abspath('lib/led.pretty')
def place(fpn,ref,val,x,y,rot,m,fields):
    fp=P.FootprintLoad(lib,fpn); fp.SetFPID(P.LIB_ID('led',fpn)); fp.SetReference(ref); fp.SetValue(val); b.Add(fp); fp.SetPosition(V(x,y)); fp.SetOrientationDegrees(rot)
    root='/' if m is None else f'/{uid(f"sheet{m}")}/'
    fp.SetPath(P.KIID_PATH(root+uid('sym'+ref))); fp.SetSheetname('/' if m is None else f'/Strings {m+1}/'); fp.SetSheetfile('led.kicad_sch' if m is None else f'strings{m+1}.kicad_sch')
    fp.Reference().SetLayer(P.F_Fab); fp.Value().SetLayer(P.F_Fab)
    for p in fp.Pads():
        if p.GetNumber() not in ('','MP'): p.SetNet(nets[pin[f'{ref}.{p.GetNumber()}']])
    for k,v in fields.items(): fp.SetField(k,v); q=fp.GetField(k); q.SetVisible(False); q.SetLayer(P.F_Fab)
    return fp
for ref,s,i,x,y,a in leds(): place('OSRAM_E3030_GW-QSLPS1',ref,'GW QSLPS1.PM 5000K',x,y,a,s//53,{**dict(LCSC=LCSC,MPN=MPN,Manufacturer='ams OSRAM'),'FT Rotation Offset':'180','FT Position Offset':'0.26,0'})   # JLC's library part is turned 180 and its origin is 0.26 mm off centre
part={}
for d in (J1,J2,J3,TH): part[d['ref']]=place(d['fp'],d['ref'],d['val'],d['x'],d['y'],d['rot'],None,{**{k:d[k] for k in ('LCSC','MPN','Manufacturer')},**({'FT Rotation Offset':'180'} if d is J3 else {})})   # cancels the export plugin's 180 rule for JST PH
for n,pts in json.load(open('build/copper.json')):
    z=P.ZONE(b); z.SetLayer(P.F_Cu); z.SetNet(nets[pin[n] if n[0]=='D' else n]); o=z.Outline(); o.NewOutline()
    for x,y in pts: o.Append(V(x,y))
    z.SetLocalClearance(MM(.2)); z.SetMinThickness(MM(.2)); z.SetPadConnection(P.ZONE_CONNECTION_FULL); z.SetIslandRemovalMode(P.ISLAND_REMOVAL_MODE_ALWAYS); b.Add(z)
def tr(n,*pts):
    for a,c in zip(pts,pts[1:]):
        t=P.PCB_TRACK(b); t.SetStart(a); t.SetEnd(c); t.SetWidth(MM(.3)); t.SetLayer(P.F_Cu); t.SetNet(n); b.Add(t)
pos=lambda r,k:[p for p in part[r].Pads() if p.GetNumber()==k][0]
j=[pos('J3',k) for k in '12']; t=[pos('TH1',k) for k in '12']
# NTC pads: match each to a J3 pin by net; the far pad is reached by a track under the connector body
near,far=sorted(t,key=lambda p:p.GetPosition().y); pn=[p for p in j if p.GetNetname()==near.GetNetname()][0]; pf=[p for p in j if p.GetNetname()==far.GetNetname()][0]
X=lambda x:MM(x+OX); at=lambda x,y:P.VECTOR2I(int(x),int(y))
print('near',near.GetNumber(),'J3',pn.GetNumber(),P.ToMM(pn.GetPosition().y)-OY,P.ToMM(pf.GetPosition().y)-OY)
assert pn.GetPosition().y>pf.GetPosition().y
tr(near.GetNet(),near.GetPosition(),at(near.GetPosition().x,pn.GetPosition().y))
yb_=far.GetPosition().y; tr(far.GetNet(),pf.GetPosition(),at(X(5.4),pf.GetPosition().y),at(X(5.4),yb_),far.GetPosition())
hl='/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints/MountingHole.pretty'
for i,(x,y) in enumerate(HOLES):
    fp=P.FootprintLoad(hl,'MountingHole_2.2mm_M2'); fp.SetFPID(P.LIB_ID('MountingHole','MountingHole_2.2mm_M2')); fp.SetReference(f'H{i+1}'); b.Add(fp); fp.SetPosition(V(x,y))
    fp.SetAttributes(P.FP_BOARD_ONLY|P.FP_EXCLUDE_FROM_BOM|P.FP_EXCLUDE_FROM_POS_FILES); fp.Reference().SetVisible(False); fp.Reference().SetLayer(P.F_Fab); fp.Value().SetLayer(P.F_Fab)
    for p in fp.Pads(): p.SetLocalClearance(MM(HKO-1.1))
for i,(x,y) in enumerate(FIDS):
    fp=P.FootprintLoad(hl.replace('MountingHole','Fiducial'),'Fiducial_1mm_Mask2mm'); fp.SetFPID(P.LIB_ID('Fiducial','Fiducial_1mm_Mask2mm')); fp.SetReference(f'FID{i+1}'); b.Add(fp); fp.SetPosition(V(x,y))
    fp.SetAttributes(P.FP_SMD|P.FP_BOARD_ONLY|P.FP_EXCLUDE_FROM_BOM|P.FP_EXCLUDE_FROM_POS_FILES); fp.Reference().SetVisible(False); fp.Reference().SetLayer(P.F_Fab)
def text(t,x,y,size,rot=0):
    o=P.PCB_TEXT(b); o.SetText(t); o.SetPosition(V(x,y)); o.SetLayer(P.F_SilkS); o.SetTextSize(P.VECTOR2I(MM(size),MM(size))); o.SetTextThickness(MM(max(.15,size*.16))); o.SetTextAngleDegrees(rot); b.Add(o)
text('LED -',5.2,12.6,2); text('LED +',155.4,46.5,1.8); text('44V 17.5A',154.9,66,1.0)
text('NTC',5.4,48,1.2); text('formlight LED A',2.6,67,1.0,90); text('7S106P  5000K',4.6,67.0,1.0,90)
def shape(k):
    s=P.PCB_SHAPE(b,k); s.SetLayer(P.Edge_Cuts); s.SetWidth(MM(.1)); return s
# Top edge butts against the other module (same board rotated 180 deg), so its two corners are square.
R=1.5; q=R*(1-2**-.5)
for a,c in (((0,0),(B,0)),((B,0),(B,BH-R)),((B-R,BH),(R,BH)),((0,BH-R),(0,0))): s=shape(P.SHAPE_T_SEGMENT); s.SetStart(V(*a)); s.SetEnd(V(*c)); b.Add(s)
for a,m,c in (((B,BH-R),(B-q,BH-q),(B-R,BH)),((R,BH),(q,BH-q),(0,BH-R))): s=shape(P.SHAPE_T_ARC); s.SetArcGeometry(V(*a),V(*m),V(*c)); b.Add(s)
s=P.PCB_SHAPE(b,P.SHAPE_T_RECT); s.SetStart(V(0,0)); s.SetEnd(V(B,BH)); s.SetLayer(P.B_Mask); s.SetFilled(True); s.SetWidth(0); b.Add(s)   # bare aluminium back
ds=b.GetDesignSettings(); ds.m_MinClearance=MM(.2); ds.m_TrackMinWidth=MM(.2); ds.m_CopperEdgeClearance=MM(.5); ds.m_HoleClearance=MM(.5); ds.m_SolderMaskExpansion=0; ds.m_SolderMaskMinWidth=MM(.1); ds.SetAuxOrigin(V(0,BH))
b.BuildConnectivity()
for k in range(6):
    P.ZONE_FILLER(b).Fill(b.Zones()); bad=[z for z in b.Zones() if z.GetFilledArea()<1e6]; print('fill',k,'unfilled',len(bad))
    if not bad: break
P.SaveBoard('led.kicad_pcb',b)
STACK='''(stackup
			(layer "F.SilkS" (type "Top Silk Screen") (color "Black"))
			(layer "F.Mask" (type "Top Solder Mask") (color "White") (thickness 0.02))
			(layer "F.Cu" (type "copper") (thickness 0.035))
			(layer "dielectric 1" (type "core") (color "Aluminum") (thickness 0.1) (material "JLC insulation 1 W/mK") (epsilon_r 4.5) (loss_tangent 0.02)
				addsublayer (color "Aluminum") (thickness 1.445) (material "Aluminum") (epsilon_r 1) (loss_tangent 0))
			(layer "B.Cu" (type "copper") (thickness 0))
			(copper_finish "HAL lead-free")
			(dielectric_constraints no)
		)
		'''
t=open('led.kicad_pcb').read(); i=t.index('(setup'); k=t.index('(',i+1)
if t.startswith('(stackup',k):
    d=0
    for e in range(k,len(t)):
        d+=(t[e]=='(')-(t[e]==')')
        if d==0: break
    t=t[:k]+t[e+1:].lstrip()
open('led.kicad_pcb','w').write(t[:k]+STACK+t[k:]); print('footprints',len(b.GetFootprints()),'zones',len(b.Zones()))
