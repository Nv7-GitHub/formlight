"""Place the driver board from build/driver.net. Run with KiCad's python. Overwrites driver.kicad_pcb.
mm, origin at the top left corner. Phase parts are given relative to the inductor centre height yL and are identical for both phases."""
import re,os,sys
import pcbnew as P
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from symlib import parse
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W,H,R=50.,110.5,3.2; OX=OY=30.; MM=P.FromMM; V=lambda x,y:P.VECTOR2I(MM(x+OX),MM(y+OY))
SYS='/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints/%s.pretty'; JLC=os.path.expanduser('~/Documents/KiCad/10.0/3rdparty/footprints/com_github_CDFER_JLCPCB-Kicad-Library/JLCPCB.pretty')
# Top edge: LED2 NTC, battery + and -. Then two identical phases, then MCU, bulk and connectors.
YL=(30.4,70.15)
POS={ # ref: x, y, rotation
'H1':(3.2,3.2,0),'H2':(W-3.2,3.2,0),'H3':(3.2,H-3.2,0),'H4':(W-3.2,H-3.2,0),
'J5':(11.4,5.25,180),'J1':(22.8,3.95,0),'J2':(36.25,3.95,0),
# 5 V supply, one row between the top connectors and inductor 1
'C8':(1.35,13.3,90),'C9':(3.45,13.3,90),'C10':(5.55,13.3,90),'L1':(9.5,13.28,180),'C7':(13.45,13.75,90),'U1':(17.45,13.4,0),'R4':(17.9,10.6,0),'C6':(21.35,13.5,90),'R3':(23.8,13.4,270),'R1':(25.6,13.4,270),
# bulk, lying in the gap between the inductors and below inductor 2
'C1':(6.75,50.27,180),'C2':(20.17,50.27,0),'C3':(6.75,90.0,180),'C4':(20.17,90.0,0),
'SW1':(3.4,97.6,0),'SW2':(9.6,97.6,0),'J7':(14.6,97.6,90),'J6':(22.7,97.7,0),
# TVS below LED1 +. 3.3 V supply between inductor 2 and the LED2 - terminal
'D1':(46,YL[0]+11.5,90),
'C11':(27.95,YL[1]-20.9,90),'U2':(33.5,YL[1]-13.55,270),'C12':(40.1,YL[1]-21.5,180),'C13':(33.7,YL[1]-18.54,0),'D2':(45,YL[1]+9.6,0),'R5':(47.8,YL[1]+9.6,0),
'J3':(18.7,H-5.2,0),'J4':(35.2,H-5.2,0)}
def rel(d,x,y,m): m.update({k:(x+a,y+b,r) for k,(a,b,r) in d.items()})
MCU={'U3':(0,0,0),'C30':(-3.5,-7.25,0),'C31':(-7.25,3.6,90),'C32':(3.5,7.25,180),'C33':(7.25,-3.6,270),'C34':(-7.25,-3.6,270),
'C36':(1.45,7.25,180),'C37':(1.45,8.2,180),'C38':(3.5,8.2,0),'C39':(1.45,9.15,180),'FB1':(4.15,9.45,0),'C104':(-3.9,7.3,0),'C204':(-1.6,7.3,0),
'R20':(-1.3,-7.3,0),'R31':(.7,-7.3,0),'R32':(2.7,-7.3,0),
'R110':(7.95,-1.3,90),'R109':(7.95,.65,90),'R210':(7.95,2.6,90),'R209':(7.95,4.55,90)}
MY=91.3; rel(MCU,41.3,MY,POS)
c0,c1,c2=32.2,30.1,28.0   # passive columns left of the MCU
for i,(c,a,d) in enumerate((('C45','R30','R25'),('C41','R26','R21'),('C42','R27','R22'),('C44','R29','R24'),('C43','R28','R23'))): y=84.4+1.2*i; POS.update({c:(c0,y,0),a:(c1,y,0),d:(c2,y,0)})
for i,row in enumerate((('C40',None,None),('C46','R36','R33'),('C47','R37','R34'),('C48','R35',None),('C215','R208',None),('C115','R108',None))):
    for x,k in zip((c0,c1,c2),row):
        if k: POS[k]=(x,90.4+1.2*i,0)
POS.update({'C5':(32.2,97.7,0),'R2':(29.8,97.82,0),'R106':(31.75,99.2,0),'R206':(28.95,99.2,0),'C35':(47.7,82.25,180)})
gx,gy=34.2,2.4   # GaN centre, relative to the inductor centre height
PH={'L#01':(12.4,0,90),'U#01':(gx,gy,0),
# input ceramics: GND pads left, VIN pads right, directly under PGND and VIN; second column faces it across the VIN bus
'C#09':(gx+1,gy+4.35,180),'C#10':(gx+1,gy+6.49,180),'C#08':(gx+1,gy+9.24,180),'C#05':(gx+5.35,gy+1.34,0),'C#06':(gx+5.35,gy+4.66,0),'C#07':(gx+5.75,gy+7.98,0),
# VCC, AGND, inputs, bootstrap
'C#03':(gx-.6,gy-3.76,180),'C#02':(gx-.6,gy-4.71,180),'R#02':(gx-.6,gy-5.85,180),'R#13':(gx-3.1,gy-3.76,0),'R#11':(gx+2.3,gy-3.76,0),'R#12':(gx+2.3,gy-4.71,0),'C#01':(gx+4.6,gy-2.71,180),'R#01':(gx+4.95,gy-1.51,0),
# output: LED+ pads up, GND pads down towards PGND
'C#11':(31.6,-6.65,270),'C#12':(35,-6.65,270),'C#13':(38.4,-6.65,270),'J#02':(46.05,-16,90),'J#01':(46.05,-.25,90),'R#05':(41.3,-6.65,270),
# shunt beside LED-, Kelvin amplifier up and to the left with its inputs facing the shunt
'R#07':(39.6,-13.53,90),'U#02':(32.95,-20.88,180),'C#14':(30.2,-18.54,0)}
for i,yl in enumerate(YL): rel({k.replace('#',str(i+1)):v for k,v in PH.items()},0,yl,POS)
POS['TH1']=(32.4,YL[1]+6.95,90)   # ground leg in the PGND pour, 1 mm from the GaN
POS.update({'FID1':(33.5,YL[0]-14,0),'FID2':(48.6,102.8,0),'FID3':(1.9,H-8.3,0)})
LAB=[('BATT +',17.6,9.4,.8),('-',43.9,7.0,.8),('NTC2',3.6,8.2,.8),('NTC1',41.7,H-7.4,.8)]+[(f'LED{i+1} {c}',46.05,yl+o,.8) for i,yl in enumerate(YL) for c,o in (('-',-8.7),('+',-7.55))]
g=lambda x,k:[i for i in x if isinstance(i,list) and i[0]==k]
t=parse(open('build/driver.net').read()); b=P.NewBoard('driver.kicad_pcb'); b.SetCopperLayerCount(4); pin={}; nets={}
for n in g(g(t,'nets')[0],'net'):
    nm=str(g(n,'name')[0][1]); nets[nm]=P.NETINFO_ITEM(b,nm); b.Add(nets[nm])
    for q in g(n,'node'): pin[str(g(q,'ref')[0][1]),str(g(q,'pin')[0][1])]=nm
fps={}
# placement file corrections, measured in JLC's preview: the plugin's 180 rule is wrong for these capacitors and JST connectors, their inductor origin is 3.0 mm and their GaN origin 0.6 mm off ours
FT=[(('C1','C2','C3','C4','J3','J4','J5'),'FT Rotation Offset','180'),(('L101','L201'),'FT Position Offset','0,-3.0'),(('U101','U201'),'FT Position Offset','0,0.6')]
for c in g(g(t,'components')[0],'comp'):
    ref=str(g(c,'ref')[0][1]); val=str(g(c,'value')[0][1]); lib,fn=str(g(c,'footprint')[0][1]).split(':',1); assert ref in POS,ref
    fp=P.FootprintLoad(os.path.abspath('lib/driver.pretty') if lib=='driver' else JLC if lib=='PCM_JLCPCB' else SYS%lib,fn); assert fp,(lib,fn)
    fp.SetFPID(P.LIB_ID(lib,fn)); fp.SetReference(ref); fp.SetValue(val); b.Add(fp); x,y,r=POS[ref]; fp.SetPosition(V(x,y)); fp.SetOrientationDegrees(r)
    fp.SetPath(P.KIID_PATH('/'+str(g(c,'tstamps')[0][1]))); fp.SetSheetname('/'); fp.SetSheetfile('driver.kicad_sch')
    for p in fp.Pads():
        if (ref,p.GetNumber()) in pin: p.SetNet(nets[pin[ref,p.GetNumber()]])
    pr={str(g(q,'name')[0][1]):(str(g(q,'value')[0][1]) if g(q,'value') else '') for q in g(c,'property')}
    for f_ in g(g(c,'fields')[0],'field') if g(c,'fields') else []:
        k=str(g(f_,'name')[0][1]); v=str(f_[2]) if len(f_)>2 and not isinstance(f_[2],list) else ''
        if k in('Footprint','Datasheet','Description') or not v: continue
        fp.SetField(k,v); q=fp.GetField(k); q.SetVisible(False); q.SetLayer(P.F_Fab)
    for r_,k,v in FT:
        if ref in r_: fp.SetField(k,v); q=fp.GetField(k); q.SetVisible(False); q.SetLayer(P.F_Fab)
    if 'exclude_from_bom' in pr: fp.SetExcludedFromBOM(True)
    if 'dnp' in pr: fp.SetDNP(True)
    if ref[0] in 'HJ' or 'FID' in ref: fp.SetExcludedFromPosFiles(ref[0]=='H' or 'FID' in ref or ref in('J6','J7'))
    if ref[0]=='H': [p.SetLocalClearance(MM(.8)) for p in fp.Pads()]   # isolated screws: 4 mm radius free of other copper on every layer
    if ref=='J6': [p.SetLocalClearance(MM(.4)) for p in fp.Pads() if not p.GetNumber()]
    big=ref[0] in 'UL' or ref in ('C1','C2','C3','C4','D1','SW1','SW2'); T=fp.Reference(); T.SetTextSize(P.VECTOR2I(MM(.8),MM(.8))); T.SetTextThickness(MM(.13)); T.SetLayer(P.F_Fab)
    fp.Value().SetLayer(P.F_Fab); fps[ref]=fp
def text(s,x,y,h=1.2,rot=0):
    o=P.PCB_TEXT(b); o.SetText(s); o.SetPosition(V(x,y)); o.SetLayer(P.F_SilkS); o.SetTextSize(P.VECTOR2I(MM(h),MM(h))); o.SetTextThickness(MM(max(.15,h*.16))); o.SetTextAngleDegrees(rot); b.Add(o)
def seg(a,c,m=None):
    s=P.PCB_SHAPE(b,P.SHAPE_T_ARC if m else P.SHAPE_T_SEGMENT); s.SetLayer(P.Edge_Cuts); s.SetWidth(MM(.1))
    s.SetArcGeometry(V(*a),V(*m),V(*c)) if m else (s.SetStart(V(*a)),s.SetEnd(V(*c))); b.Add(s)
k=R*(1-2**-.5)
seg((R,0),(W-R,0)); seg((W-R,0),(W,R),(W-k,k)); seg((W,R),(W,H-R)); seg((W,H-R),(W-R,H),(W-k,H-k)); seg((W-R,H),(R,H)); seg((R,H),(0,H-R),(k,H-k)); seg((0,H-R),(0,R)); seg((0,R),(R,0),(k,k))
for l in (P.In1_Cu,P.In2_Cu):
    z=P.ZONE(b); z.SetLayer(l); z.SetNet(nets['GND']); o=z.Outline(); o.NewOutline(); [o.Append(V(*q)) for q in ((4,.5),(W-4,.5),(W-.5,4),(W-.5,H-4),(W-4,H-.5),(4,H-.5),(.5,H-4),(.5,4))]
    z.SetLocalClearance(MM(.35)); z.SetMinThickness(MM(.2)); z.SetZoneName('GND plane'); b.Add(z)
ds=b.GetDesignSettings(); [text(*q) for q in LAB]; ds.m_MinClearance=MM(.15); ds.m_TrackMinWidth=MM(.15); ds.m_CopperEdgeClearance=MM(.3); ds.m_ViasMinSize=MM(.45); ds.m_MinThroughDrill=MM(.2); ds.m_HoleClearance=MM(.25); ds.SetAuxOrigin(V(0,H)); ds.SetBoardThickness(MM(1.6))
b.BuildConnectivity(); P.ZONE_FILLER(b).Fill(b.Zones()); tot=sum(f.GetCourtyard(P.F_CrtYd).Area() for f in fps.values())/1e12; print('courtyard area %.0f mm2 = %.0f%% of 50x%.1f'%(tot,tot/W/H*100,H)); P.SaveBoard('driver.kicad_pcb',b)
import json; pj=json.load(open('driver.kicad_pro')); pj.setdefault('board',{}).setdefault('design_settings',{}).setdefault('rules',{}).update(dict(min_clearance=.15,min_track_width=.15,min_copper_edge_clearance=.3,min_via_diameter=.45,min_through_hole_diameter=.2,min_hole_clearance=.25,min_via_annular_width=.1)); json.dump(pj,open('driver.kicad_pro','w'),indent=2)
L=lambda n,th:f'(layer "{n}" (type "copper") (thickness {th}))'; D=lambda i,k,th,m,e:f'(layer "dielectric {i}" (type "{k}") (thickness {th}) (material "{m}") (epsilon_r {e}) (loss_tangent 0.02))'
S='(stackup (layer "F.SilkS" (type "Top Silk Screen")) (layer "F.Paste" (type "Top Solder Paste")) (layer "F.Mask" (type "Top Solder Mask") (thickness 0.01524))'+L('F.Cu',.035)+D(1,'prepreg',.2104,'7628',4.4)+L('In1.Cu',.0152)+D(2,'core',1.065,'FR4',4.6)+L('In2.Cu',.0152)+D(3,'prepreg',.2104,'7628',4.4)+L('B.Cu',.035)+'(layer "B.Mask" (type "Bottom Solder Mask") (thickness 0.01524)) (layer "B.Paste" (type "Bottom Solder Paste")) (layer "B.SilkS" (type "Bottom Silk Screen")) (copper_finish "HAL lead-free") (dielectric_constraints no))\n'
t=open('driver.kicad_pcb').read(); i=t.index('(setup'); k=t.index('(',i+1)
if t.startswith('(stackup',k):
    d=0
    for e in range(k,len(t)):
        d+=(t[e]=='(')-(t[e]==')')
        if d==0: break
    t=t[:k]+t[e+1:].lstrip()
open('driver.kicad_pcb','w').write(t[:k]+S+t[k:]); print('placed',len(fps),'of',len(POS),'unused',set(POS)-set(fps))
