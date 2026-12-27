"""Schematic: root (terminals, NTC) + two sheets of 53 strings."""
from common import *
LIB='/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols/'
def sym(lib,name):
    t=open(LIB+lib+'.kicad_sym').read(); i=t.index(f'\n\t(symbol "{name}"\n')+1; d=0
    for j in range(i,len(t)):
        d+=(t[j]=='(')-(t[j]==')')
        if t[j]==')' and d==0: break
    return t[i:j+1].replace(f'(symbol "{name}"',f'(symbol "{lib}:{name}"',1)
LIBS='\n'.join(sym(*a) for a in (('Device','LED'),('Device','Thermistor_NTC'),('Connector_Generic','Conn_01x01'),('Connector_Generic','Conn_01x02')))
ROOT=uid('root'); f=lambda v:('%.3f'%v).rstrip('0').rstrip('.')
head=lambda u,paper,title:f'(kicad_sch (version 20250114) (generator "led_gen") (generator_version "9.0") (uuid "{u}") (paper "{paper}") (title_block (title "{title}") (rev "A"))\n'
prop=lambda k,v,x,y,hide:f'(property "{k}" "{v}" (at {f(x)} {f(y)} 0) (effects (font (size 1.27 1.27)){" (hide yes)" if hide else ""}))'
def inst(lib,ref,val,fp,x,y,rot,m,pins,extra):
    p=f'/{ROOT}' if m is None else f'/{ROOT}/{uid(f"sheet{m}")}'
    s=f'(symbol (lib_id "{lib}") (at {f(x)} {f(y)} {rot}) (unit 1) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (uuid "{uid("sym"+ref)}") '
    s+=prop('Reference',ref,x,y-(3.81 if m is not None else 5.08),False)+prop('Value',val,x,y+(3.81 if m is not None else 6.35),m is not None)+prop('Footprint','led:'+fp,x,y,True)
    s+=''.join(prop(k,v,x,y,True) for k,v in extra.items())+''.join(f'(pin "{n}" (uuid "{uid(ref+"p"+n)}"))' for n in pins)
    return s+f'(instances (project "led" (path "{p}" (reference "{ref}") (unit 1)))))\n'
nw=0
def wire(x1,y1,x2,y2):
    global nw; nw+=1; return f'(wire (pts (xy {f(x1)} {f(y1)}) (xy {f(x2)} {f(y2)})) (stroke (width 0) (type default)) (uuid "{uid(f"w{nw}")}"))\n'
def gl(n,x,y,rot): return f'(global_label "{n}" (shape passive) (at {f(x)} {f(y)} {rot}) (effects (font (size 1.27 1.27)) (justify {"right" if rot==180 else "left"})) (uuid "{uid(f"gl{n}{x}{y}{nw}")}"))\n'
H=S//2
for m in range(2):
    o=head(uid(f'file{m}'),'A2',f'LED strings {m*H+1}-{m*H+H} (7S each)')+f'(lib_symbols {LIBS})\n'
    for k in range(H):
        s=m*H+k; xb=50.8+(k//27)*177.8; y=38.1+(k%27)*12.7; xs=[xb+15.24+i*20.32 for i in range(SER)]
        for i in range(SER):
            o+=inst('Device:LED',f'D{s*SER+i+1}','GW QSLPS1.PM 5000K','OSRAM_E3030_GW-QSLPS1',xs[i],y,180,m,'12',dict(LCSC=LCSC,MPN=MPN,Manufacturer='ams OSRAM'))
            if i: o+=wire(xs[i-1]+3.81,y,xs[i]-3.81,y)
        o+=wire(xb,y,xs[0]-3.81,y)+wire(xs[-1]+3.81,y,xs[-1]+15.24,y)+gl(POS,xb,y,180)+gl(NEG,xs[-1]+15.24,y,0)
    open(f'strings{m+1}.kicad_sch','w').write(o+'(embedded_fonts no))\n')
r=head(ROOT,'A4','LED module, 80 x 160 mm aluminium, 7S 106P')+f'(lib_symbols {LIBS})\n'
for m in range(2):
    x,y=38.1+m*63.5,38.1
    r+=f'(sheet (at {x} {y}) (size 50.8 25.4) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (stroke (width 0.15) (type solid)) (fill (color 0 0 0 0)) (uuid "{uid(f"sheet{m}")}") (property "Sheetname" "Strings {m+1}" (at {x} {y-1} 0) (effects (font (size 1.27 1.27)) (justify left bottom))) (property "Sheetfile" "strings{m+1}.kicad_sch" (at {x} {y+26.4} 0) (effects (font (size 1.27 1.27)) (justify left top))) (instances (project "led" (path "/{ROOT}" (page "{m+2}")))))\n'
ex=lambda d:{k:d[k] for k in ('LCSC','MPN','Manufacturer')}
for d,y,n in ((J2,50.8,POS),(J1,76.2,NEG)): r+=inst('Connector_Generic:Conn_01x01',d['ref'],d['val'],d['fp'],203.2,y,0,None,'1',ex(d))+wire(198.12,y,187.96,y)+gl(n,187.96,y,180)
r+=inst('Connector_Generic:Conn_01x02','J3',J3['val'],J3['fp'],203.2,101.6,0,None,'12',ex(J3))
r+=inst('Device:Thermistor_NTC','TH1',TH['val'],TH['fp'],160.02,102.87,0,None,'12',ex(TH))
r+=wire(198.12,101.6,190.5,101.6)+wire(190.5,101.6,190.5,96.52)+wire(190.5,96.52,160.02,96.52)+wire(160.02,96.52,160.02,99.06)
r+=wire(198.12,104.14,190.5,104.14)+wire(190.5,104.14,190.5,109.22)+wire(190.5,109.22,160.02,109.22)+wire(160.02,109.22,160.02,106.68)
r+=''.join(f'(label "{n}" (at {x} {y} 0) (effects (font (size 1.27 1.27)) (justify left bottom)) (uuid "{uid("l"+n)}"))\n' for n,x,y in (('NTC_A',170.18,96.52),('NTC_B',170.18,109.22)))
r+=f'(text "Drive with constant current: 17.5 A typical (165 mA per LED), about 44 V.\\nLED maximum is 200 mA (21.2 A per module).\\nThermistor is isolated from the LED circuit." (exclude_from_sim no) (at 38.1 101.6 0) (effects (font (size 2 2)) (justify left)) (uuid "{uid("note")}"))\n'
open('led.kicad_sch','w').write(r+'(sheet_instances (path "/" (page "1"))) (embedded_fonts no))\n')
