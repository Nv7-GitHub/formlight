"""Copper polygons -> build/copper.json (needs shapely)."""
import json
from shapely.geometry import box
from shapely.ops import unary_union
from shapely.strtree import STRtree
from common import *
yt=rowy(0)-PH; yb=rowy(ROWS-1)+PH
neg=[box(EDGE,EDGE,VX+1.35,RAIL_T),box(EDGE,EDGE,X0+.2,BH-EDGE)]
pos=[box(X0+3.2,RAIL_B,B-EDGE,BH-EDGE),box(B5-.1,VY0+6*PX+OUT-.3,B-EDGE,BH-EDGE),box(VX+1.3+G+.05,HO+HKO+.1,B-EDGE,BH-EDGE)]
for g in range(GROUPS):
    l=colx(g,0); r=colx(g,SER-1)
    if g%2==0:   # '-' on the left, '+' on the right
        neg.append(box(l-PX/2-.1,RAIL_T-.1,l+KI,yb)); pos.append(box(r+AI,yt,(B5 if g==4 else r+PX/2+PLUSX/2+.1),RAIL_B+.1))
    else:
        neg.append(box(r-KI,RAIL_T-.1,r+PX/2+.1,yb)); pos.append(box(l-PX/2-PLUSX/2-.1,yt,l-AI,RAIL_B+.1))
conn=box(0,J3['y']-4.6,X0-.0,J3['y']+4.6)
nodes=[]
for s,st in enumerate(strings()):
    for k in range(1,SER):
        (x1,y1,a),(x2,y2,_)=st[k-1],st[k]        # LED k-1 cathode joins LED k anode
        if a==270:
            t,b=sorted((y1-KI,y2+AI)); 
            # K of the lower LED is on its top side: y1-OUT..y1+KI ; A of the upper LED is on its bottom side
            nodes.append((s,k,box(VX-1.3,y2+AI,VX+1.3,y1+KI)))
        else:
            t=yt if y1<rowy(.4) else y1-PY/2+G/2; b=yb if y1>rowy(ROWS-1.4) else y1+PY/2-G/2
            xs=(x2+AI,x1+KI) if a==0 else (x1-KI,x2-AI)
            nodes.append((s,k,box(min(xs),t,max(xs),b)))
neg.append(box(VX-1.3,RAIL_T-.1,VX+1.3,VY0+KI)); pos.append(box(VX-1.3,VY0+6*PX+AI,VX+1.3,VY0+6*PX+OUT+.2))
neg=unary_union(neg).difference(conn); pos=unary_union(pos)
P=[(NEG,p) for p in (neg.geoms if neg.geom_type!='Polygon' else [neg])]+[(POS,p) for p in (pos.geoms if pos.geom_type!='Polygon' else [pos])]+[(f'D{s*SER+k}.1',p) for s,k,p in nodes]
for n,p in P: assert p.geom_type=='Polygon' and not p.interiors,(n,p.geom_type,p.bounds,len(p.interiors))
print('big polys',[(n,round(p.area)) for n,p in P if n in(NEG,POS)])
geo=[p for _,p in P]; t=STRtree(geo); m=(9,)
for i,p in enumerate(geo):
    for j in t.query(p.buffer(1)):
        if j>i and P[i][0]!=P[j][0]: m=min(m,(round(p.distance(geo[j]),4),P[i][0],P[j][0],p.bounds))
print('min gap',m,'coverage %.1f%%'%(100*sum(p.area for p in geo)/B/BH))
json.dump([(n,[(round(x,4),round(y,4)) for x,y in p.exterior.coords[:-1]]) for n,p in P],open('build/copper.json','w'))
