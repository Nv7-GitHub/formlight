"""Lettering of a board: connector labels in Space Mono, FORMLIGHT in Exo 2 Bold, revision in Chakra Petch.
Run with KiCad's python: silkscreen.py led|driver. Replaces every loose silkscreen text and removes fiducials, then refills the zones.
The three fonts must be installed. Positions are the centre of the ink, in mm from the board's top left corner; size is the capital height."""
import os,re,sys,uuid
import pcbnew as P
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); N=sys.argv[1]; F=f'{N}/{N}.kicad_pcb'
MONO,EXO,CHAKRA='Space Mono','Exo 2','Chakra Petch'
OX,TEXT={'driver':(30,[
  ('FORMLIGHT',EXO,31.9,16.15,1.35),('2027r1',CHAKRA,3.5,103,1.2),('NTC1',MONO,42,103.25,1.2),('NTC2',MONO,3.4,8.5,1.3),
  ('RESET',MONO,3.45,99.92,1.1),('BOOT',MONO,9.6,99.92,1.1),('1',MONO,9.3,102.75,1.1),('9',MONO,28.1,102.75,1.1),
  ('BATT+',MONO,25.85,11.2,1.3),('BATT-',MONO,39.7,8.72,1.2),
  ('LED1-',MONO,46.05,21.56,.98),('LED1+',MONO,46.05,22.69,.98),('LED2-',MONO,46.05,61.31,.98),('LED2+',MONO,46.05,62.44,.98)]),
 'led':(20,[
  ('FORMLIGHT',EXO,28.5,77.1,2.8),('7S106P 5000K',MONO,128.5,77.1,1.7),('2027r1',CHAKRA,149,77.1,1.8),
  ('LED-',MONO,5.2,13.2,1.9),('LED+',MONO,155,47.2,1.9),('NTC',MONO,5.2,47.7,1.7),('44V',MONO,155,65.6,1.6),('17.5A',MONO,155,68.2,1.6)])}[N]
# back of the driver: pin names behind J7 and J3. J3's run away from the pins, starting at y 106.3
PINS={'CONF':10.7,'SDA':12.7,'SCL':14.7,'PUSH':16.7,'A':18.7,'B':20.7,'BACK':22.7,'GND':24.7,'5V':26.7} if N=='driver' else {}
BACK=[('TX',14.3,99.25),('RX',16.8,99.25),('UART',16.9,95.5)] if N=='driver' else []
b=P.LoadBoard(F)
old=[f for f in b.GetFootprints() if f.GetReference().startswith('FID')]+[d for d in b.GetDrawings() if d.GetClass()=='PCB_TEXT' and d.GetLayer() in(P.F_SilkS,P.B_SilkS)]
for q in old: b.Delete(q)
if N=='driver':   # ground stitching vias under RESET would cut the letters: two move down a row, one goes
    mv={(2.2,99.7):(1.55,101.),(3.5,99.7):(2.85,101.),(4.8,99.7):None}
    for v in [t for t in b.GetTracks() if t.Type()==P.PCB_VIA_T and t.GetNetname()=='GND']:
        k=(round(v.GetPosition().x/1e6-OX,2),round(v.GetPosition().y/1e6-OX,2))
        if k in mv: v.SetPosition(P.VECTOR2I(*(P.FromMM(c+OX) for c in mv[k]))) if mv[k] else b.Delete(v)
    seen=[(9.35,106.2)]   # stitching vias behind the J3 names move to the gaps between the names
    for v in [t for t in b.GetTracks() if t.Type()==P.PCB_VIA_T and t.GetNetname()=='GND']:
        x,y=v.GetPosition().x/1e6-OX,v.GetPosition().y/1e6-OX
        if not(9.5<x<28 and 106.<y<110.3): continue
        x=round(9.7+2*round((x-9.7)/2),2)
        if any(abs(x-c)<.6 and abs(y-d)<.6 for c,d in seen): b.Delete(v)
        else: seen.append((x,y)); v.SetPosition(P.VECTOR2I(P.FromMM(x+OX),P.FromMM(y+OX)))
P.ZONE_FILLER(b).Fill(b.Zones()); P.SaveBoard(F,b); base=open(F).read().rstrip(); assert base.endswith(')')
def write(items,back=()):   # the python API cannot set a font face, so the texts are written into the file
    s=''.join(f'\t(gr_text "{t}"\n\t\t(at {x:.4f} {y:.4f} 0)\n\t\t(layer "F.SilkS")\n\t\t(uuid "{uuid.uuid5(uuid.NAMESPACE_URL,N+t)}")\n\t\t(effects (font (face "{face}") (size {h:.4f} {h:.4f}) (thickness {h*.15:.4f}) (bold yes)))\n\t)\n' for t,face,x,y,h in items)
    s+=''.join(f'\t(gr_text "{t}"\n\t\t(at {x:.4f} {y:.4f} {a})\n\t\t(layer "B.SilkS")\n\t\t(uuid "{uuid.uuid5(uuid.NAMESPACE_URL,N+"back"+t)}")\n\t\t(effects (font (face "{MONO}") (size {h:.4f} {h:.4f}) (thickness {h*.15:.4f}) (bold yes)) (justify mirror))\n\t)\n' for t,x,y,h,a in back)
    open(F,'w').write(base[:-1].rstrip()+'\n'+s+')\n')
def ink():
    r={}
    for d in P.LoadBoard(F).GetDrawings():
        if d.GetClass()=='PCB_TEXT' and d.GetLayer() in(P.F_SilkS,P.B_SilkS):
            p=P.SHAPE_POLY_SET(); d.TransformTextToPolySet(p,0,P.FromMM(.002),P.ERROR_INSIDE); q=p.BBox(); r[d.GetText()]=(q.Centre().x/1e6,q.Centre().y/1e6,q.GetWidth()/1e6,q.GetHeight()/1e6)
    return r
from_cap={EXO:'FORMLIGHT',MONO:'LED1H',CHAKRA:'2027r1'}
write([(s,f,0,0,1) for f,s in from_cap.items()]); r=ink(); cap={f:r[s][3] for f,s in from_cap.items()}   # ink height at size 1
items=[(t,f,x+OX,y+OX,h/cap[f]) for t,f,x,y,h in TEXT]
k=1.1/cap[MONO]; back=[(t,x+OX,y+OX,k,0) for t,x,y in BACK]+[(t,x+OX,108+OX,k,90) for t,x in PINS.items()]; write(items,back); r=ink()
items=[(t,f,2*x-r[t][0],2*y-r[t][1],h) for t,f,x,y,h in items]
back=[(t,2*x-r[t][0],2*y-r[t][1]+(106.3+OX+r[t][3]/2-y if a else 0),h,a) for t,x,y,h,a in back]; write(items,back)
for t,(x,y,w,h) in ink().items(): print(f'{t:14s} centre {x-OX:.2f},{y-OX:.2f}  {w:.2f} x {h:.2f} mm')
b=P.LoadBoard(F); P.SaveBoard(F,b)
