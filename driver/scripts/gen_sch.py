"""Driver schematic: one flat sheet, one box per function. Coordinates are in units of 2.54 mm. Overwrites driver.kicad_sch."""
import uuid,math,re
from symlib import *
U=2.54; NS=uuid.UUID('6f1d2c1e-0000-4000-8000-5a5a5a5a5a5a'); uid=lambda s:str(uuid.uuid5(NS,s)); f=lambda v:('%.4f'%v).rstrip('0').rstrip('.') or '0'
ROOT=uid('root'); DATE='2026-12-27'
RES='PCM_JLCPCB-Resistors:'; CAP='PCM_JLCPCB-Capacitors:'
EX={ # extended parts: symbol, value, footprint, LCSC, MPN, manufacturer
'GAN':('driver:LMG2100R044RARR','LMG2100R044RARR','driver:TI_RAR0017B_VQFN-FCRLF-17_4.5x5.5mm','C22453052','LMG2100R044RARR','TI'),
'MCU':('MCU_ST_STM32G4:STM32G474RBTx','STM32G474RBT3','Package_QFP:LQFP-64_10x10mm_P0.5mm','C1235414','STM32G474RBT3','ST'),
'INA':('Amplifier_Current:INA240A2PW','INA240A2QPWRQ1','Package_SO:TSSOP-8_4.4x3mm_P0.65mm','C544529','INA240A2QPWRQ1','TI'),
'SHUNT':('Device:R','3mΩ','driver:R_Shunt_2512_Milliohm_HoYLR_3mR','C5375459','','HoYLR'),
'LPWR':('driver:L_FC-SE2918-100M-28A','10uH','driver:L_Fangcheng_FC-SE2918','C3037600','FC-SE2918-100M-28A','Fangcheng'),
'CHV':('Device:C','10uF','Capacitor_SMD:C_1210_3225Metric','C576517','GRM32EC72A106KE05L','Murata'),
'CBULK':('Device:C_Polarized','100uF','Capacitor_SMD:CP_Elec_10x12.5','C53120969','MA80V100M10X12',''),
'BUCK':('Regulator_Switching:LM5166X','LM5166XDRCR','Package_SON:Texas_S-PVSON-N10_ThermalVias','C2876564','LM5166XDRCR','TI'),
'L5V':('Device:L','47uH','Inductor_SMD:L_Changjiang_FNR5040S','C167974','FNR5040S470MT','Changjiang'),
'LDO':('Regulator_Linear:AZ1117-3.3','AZ1117CH-3.3TRG1','Package_TO_SOT_SMD:SOT-223-3_TabPin2','C92102','AZ1117CH-3.3TRG1','Diodes'),
'TVS':('Device:D_Zener','SMCJ60A','Diode_SMD:D_SMC','C1975272','SMCJ60A','Vishay'),
'DISP':('Connector_Generic_MountingPin:Conn_01x09_MountingPin','Display + knob','driver:JST_PH_S9B-PH-SM4-TB_1x09-1MP_P2.00mm_Horizontal','C495694','S9B-PH-SM4-TB','JST'),
'NTCJ':('Connector_Generic_MountingPin:Conn_01x02_MountingPin','LED NTC','driver:JST_PH_S2B-PH-SM4-TB_1x02-1MP_P2.00mm_Horizontal','C54582899','XY-S2B-PH-SM4-TB','XYECONN'),
'NTC':('Device:Thermistor_NTC','10kΩ','Resistor_SMD:R_0402_1005Metric','C77131','NCP15XH103F03RC','Murata'),
'TERM':('Connector_Generic:Conn_01x01','TS34031','driver:XFCN_TS34031','C481441','TS34031','XFCN'),
'SWD':('Connector:Conn_ARM_SWD_TagConnect_TC2030-NL','TC2030-NL','Connector:Tag-Connect_TC2030-IDC-NL_2x03_P1.27mm_Vertical','','',''),
'UART':('Connector_Generic:Conn_01x02','UART','Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical','','',''),
'HOLE':('Mechanical:MountingHole_Pad','M3','MountingHole:MountingHole_3.2mm_M3_Pad_Via','','',''),
'FID':('Mechanical:Fiducial','Fiducial','Fiducial:Fiducial_1mm_Mask2mm','','','')}
CHK={RES+'0402,33Ω':'C25105',RES+'0402,4.7kΩ':'C25900',RES+'0402,10kΩ':'C25744',RES+'0402,100Ω':'C25076',RES+'0402,1kΩ':'C11702',RES+'0402,0Ω':'C17168',RES+'0402,56kΩ':'C25796',
RES+'0603,2.2Ω':'C22939',RES+'0603,100Ω':'C22775',RES+'0603,100kΩ':'C25803',RES+'0603,4.99kΩ':'C23046',CAP+'0402,100nF':'C1525',CAP+'0402,10nF':'C15195',CAP+'0402,1uF':'C52923',CAP+'0805,100nF':'C28233',
CAP+'0805,10uF':'C15850',CAP+'0805,22uF':'C45783','PCM_JLCPCB-Inductors:Ferrite,0603,(2)':'C14709','PCM_JLCPCB-Diodes:LED,0603,Red':'C2286','PCM_JLCPCB-Connectors_Buttons:Tactile Button, 160gf, 12V, 50mA, 4.0mm':'C720477'}

VOLT={'CHV':'100V','CBULK':'80V'}
syms={}; o=[]; wires=[]; pp=[]; P={}; cnt=[0,0]
BELOW={f'R{i}' for i in (*range(26,31),36,37)}
def nid(k=''): cnt[0]+=1; return uid(f'flat{cnt[0]}{k}')
def fld(k,v,x,y,ang=0,size=1.27,just='',hide=False):
    return f'(property "{k}" "{v}" (at {f(x*U)} {f(y*U)} {ang}) (effects (font (size {size} {size})){f" (justify {just})" if just else ""}{" (hide yes)" if hide else ""}))'
def part(kind,ref,x,y,rot=0,val=None,mir=None,dnp=False,bom=True,at=None,just='left',showval=True):
    """at: (dx,dy) of the reference; the value goes one unit below it."""
    ex=EX.get(kind); lid=ex[0] if ex else kind; sym=syms.setdefault(lid,get(lid)); pr=props(sym); pw=lid.startswith('power:')
    if ex: v,fp,extra=ex[1],ex[2],{'LCSC':ex[3],'MPN':ex[4],'Manufacturer':ex[5]}
    else:
        v,fp=pr['Value'],pr.get('Footprint',''); extra={'LCSC':pr['LCSC']} if 'LCSC' in pr else {}
        if lid in CHK: assert CHK[lid]==pr['LCSC'],(lid,pr['LCSC'])
        elif not pw: raise Exception('unlisted '+lid)
    v=val or v; a=math.radians(rot); here=set(); ps=pins(sym)
    for n,(px,py,*_) in ps.items():
        vx,vy=px,-py
        if mir=='y': vx=-vx
        q=(round(x+(vx*math.cos(a)+vy*math.sin(a))/U,3),round(y+(-vx*math.sin(a)+vy*math.cos(a))/U,3)); P[ref,n]=q; here.add(q)
    pp.extend(here)
    if pw: cnt[1]+=1; ref=('#FLG' if 'FLAG' in lid else '#PWR')+f'{cnt[1]:03d}'
    T=[]; F=lambda k,t,dx,dy,**kw: T.append(fld(k,t,x+dx,y+dy,**kw)); A=90 if rot in(90,270) else 0
    isR,isC=lid.startswith(RES),lid.startswith(CAP) or lid in('Device:C','Device:C_Polarized'); vv=VOLT.get(kind) or pr.get('Voltage Rated','')
    if pw:
        F('Reference',ref,0,0,hide=True)
        if 'FLAG' in lid or ('GND' in lid and rot): F('Value',v,0,0,hide=True)
        elif rot==90: F('Value',v,-1.5,0,ang=90,just='left')
        elif rot==270: F('Value',v,1.5,0,ang=90,just='right' if 0 else 'left')
        else: F('Value',v,0,2 if 'GND' in lid else -2)
    elif isR:
        if A: F('Reference',ref,0,.95 if ref in BELOW else -.9,ang=90)
        else: F('Reference',ref,.9,0,just='left')
        F('Value',v,0,0,ang=90,size=.8)
    elif isC:
        L=1.05 if lid.startswith(CAP) else 1.4; z=.8 
        if A: F('Reference',ref,0,-3.4,ang=90); F('Value',v,0,-2.4,ang=90,size=z); F('Voltage Rated',vv,0,-1.5,ang=90,size=z)
        else: F('Reference',ref,L,-.95,just='left'); F('Value',v,L,0,size=z,just='left'); F('Voltage Rated',vv,L,.85,size=z,just='left')
    else:
        dx,dy=at if at else ((0,-2) if A else (1,-.5)); j='' if (A or just=='c') else just
        F('Reference',ref,dx,dy,ang=A,just=j); F('Value',v,dx,dy+.95,ang=A,just=j,hide=not showval)
    F('Footprint',fp,0,0,hide=True)
    for k,q in extra.items():
        if q: F(k,q,0,0,hide=True)
    o.append(f'(symbol (lib_id "{lid}") (at {f(x*U)} {f(y*U)} {rot}) {f"(mirror {mir}) " if mir else ""}(unit 1) (exclude_from_sim no) (in_bom {"yes" if bom and not pw else "no"}) (on_board yes) (dnp {"yes" if dnp else "no"}) (uuid "{nid(ref)}")'+''.join(T)+''.join(f'(pin "{n}" (uuid "{nid("p"+n)}"))' for n in ps)+f'(instances (project "driver" (path "/{ROOT}" (reference "{ref}") (unit 1)))))')
def W(*pts):
    for a,b in zip(pts,pts[1:]):
        assert a[0]==b[0] or a[1]==b[1],(a,b)
        if a!=b: wires.append((a,b))
def gnd(x,y,rot=0,n='GND'): part('power:'+n,'_',x,y,rot)
rail=lambda n,x,y,rot=0: part('power:'+n,'_',x,y,rot)
def L(n,x,y,left=False):
    """net label sitting on a wire; left=True puts the text to the left of the point"""
    pp.append((x,y)); o.append(f'(label "{n}" (at {f(x*U)} {f(y*U)} {180 if left else 0}) (effects (font (size 1.27 1.27)) (justify {"right" if left else "left"} bottom)) (uuid "{nid(n)}"))')
def nc(x,y): o.append(f'(no_connect (at {f(x*U)} {f(y*U)}) (uuid "{nid("nc")}"))')
def text(t,x,y): o.append(f'(text "{t}" (exclude_from_sim no) (at {f(x*U)} {f(y*U)} 0) (effects (font (size 1.27 1.27)) (justify left)) (uuid "{nid("t")}"))')
def box(t,x,y,w,h): o.append(f'(text_box "{t}" (exclude_from_sim no) (at {f(x*U)} {f(y*U)} 0) (size {f(w*U)} {f(h*U)}) (margins 0.9525 0.9525 0.9525 0.9525) (stroke (width 0) (type solid)) (fill (type none)) (effects (font (size 1.27 1.27)) (justify left top)) (uuid "{nid("b")}"))')
def bank(kinds,refs,x,y,dx=3.5,g='GND'):
    """parallel capacitors from rail y down to rail y+3"""
    for i,r in enumerate(refs): part(kinds if isinstance(kinds,str) else kinds[i],r,x+i*dx,y+1.5)
    e=x+(len(refs)-1)*dx; W((x,y),(e,y)); W((x,y+3),(e,y+3)); gnd(e,y+3,n=g)
# ---------------- battery input
box('BATTERY INPUT',8,8,56,18)
part('TERM','J1',14,15,180,val='BATT +',at=(-2.6,.5),just='c'); part('TERM','J2',14,18,180,val='BATT -',at=(-2.6,.5),just='c')
W((16,15),(46,15)); W((16,18),(38,18)); rail('+BATT',18,15); part('TVS','D1',20.5,16.5,270,at=(0,2.6),just='c')
bank('CBULK',['C1','C2','C3','C4'],26,15,4)
part(RES+'0603,100kΩ','R1',46,16.5); part(RES+'0603,4.99kΩ','R2',46,19.5); gnd(46,21); W((46,18),(58,18)); part(CAP+'0402,100nF','C5',50,19.5); gnd(50,21); L('VBAT_SNS',58,18,True)
text('14S, 46-58.8V\\nFuse, BMS and antispark are external',44,10.5)
# ---------------- 5 V
box('5V REGULATOR',8,27,56,20)
rail('+BATT',11,36); W((11,36),(12,36)); part(RES+'0603,100Ω','R3',13.5,36,90); W((15,36),(29,36)); bank(['CHV',CAP+'0805,100nF'],['C6','C7'],17,36,4); L('VIN_5V',23,36)
part('BUCK','U1',33,39,at=(0,-5.8),just='c'); W((29,37),(28,37),(28,36)); nc(29,39); nc(29,40); W((29,42),(28,42),(28,44),(33,44)); gnd(33,44)
nc(37,40); W((37,41),(39,41)); part(RES+'0402,56kΩ','R4',39,42.5); gnd(39,44); W((37,36),(41,36)); L('SW_5V',37.5,36); part('L5V','L1',42.5,36,90,at=(0,-1.9)); W((44,36),(60,36)); W((37,38),(46,38),(46,36))
bank(CAP+'0805,22uF',['C8','C9','C10'],49,36,4); rail('+5V',60,36)
text('PFM, 750mA peak, 300mA max\\n100Ω keeps plug-in spikes under the 68V rating',41,29.5)
# ---------------- 3.3 V
box('3.3V REGULATOR',8,48,56,17)
rail('+5V',12,55); W((12,55),(21,55)); part(CAP+'0805,10uF','C11',16,56.5); gnd(16,58); part('LDO','U2',24,55,at=(0,-3.2),just='c'); gnd(24,58)
W((27,55),(43,55)); bank([CAP+'0805,22uF',CAP+'0402,100nF'],['C12','C13'],31,55,4); rail('+3V3',43,55); part(RES+'0402,1kΩ','R5',43,56.5); part('PCM_JLCPCB-Diodes:LED,0603,Red','D2',43,59.5); gnd(43,61)
# ---------------- NTCs
box('THERMISTORS',8,66,56,25)
for i,y in enumerate((74,84)):
    part('NTCJ',f'J{4+i}',12,y,mir='y',val=f'LED{i+1}',at=(0,-2.1),just='c'); W((14,y),(20,y)); W((14,y+1),(15,y+1),(15,y+3),(12,y+3)); gnd(12,y+3)
    rail('+3.3VA',19,y-3); part(RES+'0402,10kΩ',f'R{33+i}',19,y-1.5); part(RES+'0402,1kΩ',f'R{36+i}',21.5,y,90); W((23,y),(32,y)); part(CAP+'0402,100nF',f'C{46+i}',25,y+1.5); gnd(25,y+3); L(f'NTC_LED{i+1}',32,y,True)
rail('+3.3VA',42,71); part(RES+'0402,10kΩ','R35',42,72.5); part('NTC','TH1',42,75.5,at=(1.3,-.5)); gnd(42,77); W((42,74),(56,74)); part(CAP+'0402,100nF','C48',48,75.5); gnd(48,77); L('NTC_DRV',56,74,True); text('All 10kΩ B3380',40,83)
# ---------------- mounting, ERC flags
for i in range(4): part('HOLE',f'H{i+1}',10+i*2.5,94.5,bom=False,at=(0,-1.9),just='c',showval=False)
for i in range(4): nc(10+i*2.5,95.5)   # screws stay isolated: no net on the mounting holes
for i in range(3): part('FID',f'FID{i+1}',10+i*3.5,102,bom=False,at=(0,-1.5),just='c',showval=False)
box('ERC FLAGS',22,92,42,15)
for i,n in enumerate(('+BATT','+5V','+3.3VA','GND')): x=26+i*7; rail(n,x,97) if n!='GND' else gnd(x,97); W((x,97),(x+3,97)); part('power:PWR_FLAG','_',x+3,97)
for i,n in enumerate(('VIN_5V','VCC1','VCC2')): x=25+i*7; W((x,103),(x+4,103)); L(n,x,103); part('power:PWR_FLAG','_',x+4,103)
for i,n in enumerate(('GND1','GND2')): x=47+i*7; gnd(x,103,n=n); W((x,103),(x+3,103)); part('power:PWR_FLAG','_',x+3,103)
# ---------------- MCU
box('STM32G474',66,8,62,58)
rail('+3V3',70,14); bank([CAP+'0402,100nF']*5+[CAP+'0805,10uF'],['C30','C31','C32','C33','C34','C35'],70,14); text('VDD Decoupling',76,12)
rail('+3V3',96,14); W((96,14),(97,14)); part('PCM_JLCPCB-Inductors:Ferrite,0603,(2)','FB1',98.5,14,90,val='120Ω 2A',at=(0,1.7)); W((100,14),(119,14)); bank([CAP+'0402,1uF',CAP+'0402,100nF']*2,['C36','C37','C38','C39'],103,14); rail('+3.3VA',119,14); text('Analog Decoupling',104,12)
part('MCU','U3',96,42,at=(2,20.3)); M={'PC0':'NTC_LED1','PC1':'NTC_LED2','PC2':'NTC_DRV','PA0':'ISNS2','PA1':'ISNS1','PA2':'VBAT_SNS','PA3':'VOUT1_SNS','PA6':'VOUT2_SNS','PC6':'PWM2_HI','PC7':'PWM2_LI','PC8':'PWM1_HI','PC9':'PWM1_LI','PA8':'ENC_A','PA9':'ENC_B','PA10':'ENC_PUSH','PA11':'BTN_CONFIRM','PA12':'BTN_BACK','PA13':'SWDIO','PA14':'SWCLK','PB3':'SWO','PA15':'OLED_SCL','PB7':'OLED_SDA','PC10':'DBG_TX','PC11':'DBG_RX','PG10':'NRST','PB8':'BOOT0'}
used=set()
for n,(px,py,r,name,ty,_,h) in pins(syms[EX['MCU'][0]]).items():
    nm=re.split(r'[-/]',name)[0]; q=P['U3',n]
    if nm in M: r=px>0; e=q[0]+(6 if r else -5); W(q,(e,q[1])); L(M[nm],e,q[1],r); used.add(nm)
    elif ty=='bidirectional': nc(*q)
assert used==set(M),set(M)-used
W((94,23),(98,23)); rail('+3V3',95,23); rail('+3.3VA',99,23); W((96,61),(97,61)); gnd(96,61); rail('+3.3VA',89,26,90)
W((112,26),(121,26)); L('NRST',112,26); part(CAP+'0402,100nF','C40',116,27.5); gnd(116,29); W((116,29),(121,29)); BT='PCM_JLCPCB-Connectors_Buttons:Tactile Button, 160gf, 12V, 50mA, 4.0mm'
part(BT,'SW1',123,27,val='RESET',at=(1.6,0)); part(BT,'SW2',123,36,val='BOOT',at=(1.6,0)); W((121,35),(119,35)); rail('+3V3',119,35); W((112,38),(121,38)); L('BOOT0',112,38); part(RES+'0402,10kΩ','R20',117,39.5); gnd(117,41)
part('SWD','J6',118,50,mir='y',bom=False,at=(2.2,-.4),just='right',showval=False); rail('+3V3',*P['J6','1']); gnd(*P['J6','5'])
for k,n in((2,'SWDIO'),(3,'NRST'),(4,'SWCLK'),(6,'SWO')): q=P['J6',str(k)]; W(q,(q[0]-4,q[1])); L(n,q[0]-4,q[1])
part('UART','J7',118,60,dnp=True,bom=False,at=(1,0))
for k,n in((1,'DBG_TX'),(2,'DBG_RX')): q=P['J7',str(k)]; W(q,(q[0]-5,q[1])); L(n,q[0]-5,q[1])
# ---------------- display
box('DISPLAY + KNOB',66,67,62,40)
part('DISP','J3',70,83,mir='y',val='PH 9 PIN',at=(0,-7.2),just='c'); gnd(*P['J3','MP']); IO=[('CONFIRM','BTN_CONFIRM',1),('PUSH','ENC_PUSH',4),('A','ENC_A',5),('B','ENC_B',6),('BACK','BTN_BACK',7)]
for a,n,k in IO: q=P['J3',str(k)]; W(q,(q[0]+6,q[1])); L('IN_'+a,q[0]+6,q[1],True)
q=P['J3','8']; W(q,(q[0]+1,q[1])); gnd(q[0]+1,q[1],90); q=P['J3','9']; W(q,(q[0]+1,q[1])); rail('+5V',q[0]+1,q[1],270)
for i,n in enumerate(('SDA','SCL')): q=P['J3',str(2+i)]; x=80+4*i; W(q,(x,q[1]),(x,78)); L('OLED_'+n,q[0]+6,q[1],True); part(RES+'0402,4.7kΩ',f'R{31+i}',x,76.5)
W((80,75),(84,75)); rail('+3V3',80,75)
for i,(a,n,k) in enumerate(IO):
    x=91+18*(i%2); y=76+11*(i//2); W((x,y),(x+6,y)); L('IN_'+a,x,y); rail('+3V3',x+5,y-3); part(RES+'0402,10kΩ',f'R{21+i}',x+5,y-1.5); part(RES+'0402,1kΩ',f'R{26+i}',x+7.5,y,90); W((x+9,y),(x+16,y)); part(CAP+'0402,10nF',f'C{41+i}',x+10,y+1.5); gnd(x+10,y+3); L(n,x+16,y,True)
# ---------------- phases
for p in '12':
    X=130; Y=8 if p=='1' else 57; q=lambda x,y:(X+x,Y+y); w=lambda *a:W(*[q(*i) for i in a]); r=lambda n:f'{p}{n:02d}'; pt=lambda k,ref,x,y,*a,**b: part(k,ref,X+x,Y+y,*a,**b); g='GND'+p
    box(f'GAN BUCK {p} (LED MODULE {p})',X,Y,98,47 if p=='1' else 50)
    pt('GAN','U'+r(1),30,22,at=(0,-7.2),just='c')
    w((36,18),(38,18),(38,6),(40,6)); rail('+BATT',*q(38,6)); bank(['CHV']*4+[CAP+'0805,100nF']*2,['C'+r(i) for i in range(5,11)],*q(40,6),4)
    text('C1-C4 carry the ripple, these carry the edges\\n100nF go closest to VIN/PGND',*q(64,7))
    w((36,20),(41,20),(41,15),(42,15)); pt(RES+'0603,2.2Ω','R'+r(1),43.5,15,90); w((45,15),(46,15)); pt(CAP+'0402,100nF','C'+r(1),47.5,15,90); w((49,15),(51,15),(51,22)); w((36,21),(38,21),(38,22)); w((36,22),(53,22)); L('SW'+p,*q(43,22)); w((36,25),(36,26)); gnd(*q(36,26))
    pt('LPWR','L'+r(1),56,22,at=(0,-2.4),just='c'); nc(*P['L'+r(1),'3']); w((59,22),(92,22)); bank('CHV',['C'+r(i) for i in range(11,14)],*q(61,22),4); pt('TERM','J'+r(1),94,22,val='LED +',at=(.9,-.4)); L('LED%s+'%p,*q(92,22),True)
    pt(RES+'0603,100kΩ','R'+r(5),85,23.5); pt(RES+'0603,4.99kΩ','R'+r(6),85,26.5); gnd(*q(85,28)); w((85,25),(96,25)); pt(CAP+'0402,100nF','C'+r(4),89.5,26.5); gnd(*q(89.5,28)); L(f'VOUT{p}_SNS',*q(96,25),True)
    pt('TERM','J'+r(2),94,32,val='LED -',at=(.9,-.4)); w((60,32),(92,32)); L('LED%s-'%p,*q(92,32),True); pt('SHUNT','R'+r(7),60,33.5,at=(-3,-.5)); gnd(*q(60,35)); w((64,32),(64,38),(67,38)); w((60,35),(62,35),(62,40),(67,40))
    pt('INA','U'+r(2),70,39,at=(4.6,-2.8),just='c'); rail('+3V3',*q(69,36)); w((69,42),(71,42)); gnd(*q(70,42)); w((73,39),(74,39)); pt(RES+'0402,100Ω','R'+r(8),75.5,39,90); w((77,39),(86,39)); pt(CAP+'0402,10nF','C'+r(15),79,40.5); gnd(*q(79,42)); L('ISNS'+p,*q(86,39),True); rail('+3V3',*q(91,38)); pt(CAP+'0402,100nF','C'+r(14),91,39.5); gnd(*q(91,41))
    text('3mΩ * 50V/V = 0.15V/A, 22A full scale\\nKelvin from the inner edges of the shunt',*q(38,40))
    rail('+5V',*q(8,12)); w((8,12),(9,12)); pt(RES+'0603,2.2Ω','R'+r(2),10.5,12,90); w((12,12),(24,12),(24,18)); bank([CAP+'0402,1uF',CAP+'0402,100nF'],['C'+r(2),'C'+r(3)],*q(14,12),4,g); L('VCC'+p,*q(24,12),True)
    for i,(n,y) in enumerate((('HI',20),('LI',27))): w((4,y),(10,y)); L(f'PWM{p}_{n}',*q(4,y)); pt(RES+'0402,33Ω','R'+r(9+i),11.5,y,90); pt(RES+'0402,4.7kΩ','R'+r(11+i),16,y+1.5); gnd(*q(16,y+3),n=g); L(n+p,*q(18.5,y))
    w((13,20),(24,20)); w((13,27),(22,27),(22,21),(24,21)); w((24,26),(24,29)); gnd(*q(24,29),n=g)
    gnd(*q(8,37),n=g); w((8,37),(9,37)); pt(RES+'0402,0Ω','R'+r(13),10.5,37,90); w((12,37),(13,37)); gnd(*q(13,37)); text(f'{g} = driver AGND, tied to GND\\nhere only, never at the GaN part',*q(17,37))
text('200kHz, two phases 180° apart, 44V at up to 19A per module',150,109)
# ---------------- write
pts={q for w in wires for q in w}|set(pp); J=[]
for q in pts:
    c=sum(q in w for w in wires)+pp.count(q)
    for a,b in wires:
        if q not in(a,b) and (a[0]==b[0]==q[0] and min(a[1],b[1])<q[1]<max(a[1],b[1]) or a[1]==b[1]==q[1] and min(a[0],b[0])<q[0]<max(a[0],b[0])): c+=2
    if c>2: J.append(q)
t=f'(kicad_sch (version 20250114) (generator "driver_gen") (generator_version "9.0") (uuid "{ROOT}") (paper "A2") (title_block (title "formlight driver") (date "{DATE}") (rev "A"))\n(lib_symbols {chr(10).join(dump(x) for x in syms.values())})\n'+'\n'.join(o)+'\n'
t+=''.join(f'(junction (at {f(a*U)} {f(b*U)}) (diameter 0) (color 0 0 0 0) (uuid "{nid("j")}"))\n' for a,b in J)
t+=''.join(f'(wire (pts (xy {f(a[0]*U)} {f(a[1]*U)}) (xy {f(b[0]*U)} {f(b[1]*U)})) (stroke (width 0) (type default)) (uuid "{nid("w")}"))\n' for a,b in wires)
open(HERE+'/driver.kicad_sch','w').write(t+'(sheet_instances (path "/" (page "1")))(embedded_fonts no))\n')
