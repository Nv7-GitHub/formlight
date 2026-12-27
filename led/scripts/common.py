"""LED module geometry, mm, board frame (origin top left, y down). Single copper layer.

105 strings lie along x in 5 groups x 21 rows; groups are mirrored so neighbours share a bus:
  bus 0(-) g0 bus 1(+) g1 bus 2(-) g2 bus 3(+) g3 bus 4(-) g4 bus 5(+)
'-' buses hang from the rail on the top edge (terminal J1, left end), '+' buses from the rail on
the bottom edge (terminal J2, right end), so every string sees nearly the same total copper drop.
String 106 is vertical, at the right end.
"""
import uuid
NS=uuid.UUID('0a4e7c52-1f0b-4b57-9d3e-3030c0ffee01')
uid=lambda s:str(uuid.uuid5(NS,s))
B,BH=160.0,80.0
SER,GROUPS,ROWS=7,5,21
PX,PY=3.9,3.3                 # series pitch, row pitch (3.0 mm LED body)
PLUSX=1.5                     # extra width at the two interior '+' buses (anode pads are narrow)
KI,AI,OUT,PH=.13,.83,1.86,1.15  # LED land pattern: cathode inner, anode inner, outer, half height
EDGE=.8; G=.2; GR=.25         # copper to edge, node gap, rail gap
AW=GROUPS*SER*PX+2*PLUSX
X0=(B-AW)/2; Y0=(BH-ROWS*PY)/2
gx=[X0+g*SER*PX+(1 if g>=1 else 0)*PLUSX+(1 if g>=3 else 0)*PLUSX for g in range(GROUPS)]
colx=lambda g,c:gx[g]+(c+.5)*PX
rowy=lambda r:Y0+(r+.5)*PY
RAIL_T=rowy(0)-PH-GR; RAIL_B=rowy(ROWS-1)+PH+GR
B5=gx[4]+SER*PX+.8            # right edge of bus 5 beside string 106
VX=B5+G+1.3; VY0=RAIL_T+.1+OUT   # string 106 centre x, top LED y
def strings():
    """each: 7 x (x, y, footprint rotation), '+' end first"""
    o=[]
    for g in range(GROUPS):
        k_left=g%2==0                          # cathode faces the '-' bus
        cs=range(SER-1,-1,-1) if k_left else range(SER)
        for r in range(ROWS): o.append([(colx(g,c),rowy(r),0 if k_left else 180) for c in cs])
    o.append([(VX,VY0+i*PX,270) for i in range(SER-1,-1,-1)])
    return o
S=GROUPS*ROWS+1; assert S==106
def leds(): return [(f'D{s*SER+i+1}',s,i,x,y,a) for s,st in enumerate(strings()) for i,(x,y,a) in enumerate(st)]
NEG,POS='LED-','LED+'
J1=dict(ref='J1',val='LED-',fp='XFCN_TS34031',LCSC='C481441',MPN='TS34031',Manufacturer='XFCN',x=5.2,y=22.0,rot=90)
J2=dict(ref='J2',val='LED+',fp='XFCN_TS34031',LCSC='C481441',MPN='TS34031',Manufacturer='XFCN',x=155.0,y=56.0,rot=90)
J3=dict(ref='J3',val='NTC',fp='JST_PH_S2B-PH-SM4-TB',LCSC='C54582899',MPN='XY-S2B-PH-SM4-TB',Manufacturer='XYECONN',x=5.2,y=54.0,rot=270)
TH=dict(ref='TH1',val='10k NTC B3380',fp='R_0402_1005Metric',LCSC='C77131',MPN='NCP15XH103F03RC',Manufacturer='muRata',x=9.1,y=59.7,rot=90)
HEAD=3.8; HO=HEAD/2+.1        # M2 pan head; hole centre leaves 0.1 mm of board outside the head
HOLES=[(x,y) for y in (HO,BH-HO) for x in (HO,B/2,B-HO)]; HKO=2.75   # copper keep-out radius: clears a 5 mm M2 washer
FIDS=[(8.2,70.0),(155.5,12.0),(5.2,38.0)]
RING=dict(inset=5.8,section=1.5,r=10.0)   # assumed O-ring centreline from board edge
WET=RING['inset']+RING['section']/2+.25   # assumed cooled area starts here
LCSC='C35805704'; MPN='GW QSLPS1.PM-L2L4-XX53-1-150-R18'
