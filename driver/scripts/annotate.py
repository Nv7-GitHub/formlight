"""Draw the main current paths on the placement render -> renders/driver_paths.png (needs build/big.png from build_pcb.sh)"""
from PIL import Image,ImageDraw,ImageFont
YL=(30.4,70.15); GX,GY=34.2,2.4; W,H=50,110.5
a=Image.open('build/big.png').convert('RGBA'); px=a.convert('RGB').load(); w,h=a.size
xs=[x for x in range(w) if px[x,h//2]!=(0,0,0)]; ys=[y for y in range(h) if px[w//2,y]!=(0,0,0)]; X0,Y0,X1,Y1=min(xs),min(ys),max(xs),max(ys); S=(X1-X0)/W
o=Image.new('RGBA',a.size,(0,0,0,0)); d=ImageDraw.Draw(o); q=lambda x,y:(X0+x*S,Y0+y*S)
col=dict(batt=(220,40,40,120),gnd=(40,90,220,105),sw=(255,150,0,190),led=(20,160,70,130),loop=(255,0,200,255),sense=(120,60,200,255))
poly=lambda c,*p:d.polygon([q(*i) for i in p],fill=col[c])
for y in YL:
    g=y+GY; x=GX
    poly('sw',(23.4,y+2.7),(29.6,y+2.7),(x-1.7,g),(x-1.7,g+2.7),(29.6,y+7.8),(23.4,y+7.8))
    poly('led',(23.4,y-7.7),(30,y-9),(42.5,y-9),(49.6,y-7),(49.6,y+6.4),(42.5,y+6.4),(42.5,y-7.2),(29.8,y-7.2),(29.6,y-2.7),(23.4,y-2.7))
    poly('led',(37.6,y-12.6),(42.5,y-12.6),(42.5,y-22.6),(49.6,y-22.6),(49.6,y-9.5),(37.6,y-9.5))
    poly('batt',(x+1.7,g),(x+4.9,g),(x+4.9,g+10.8),(x+1.7,g+10.8))
    poly('gnd',(x-1,g-.3),(x+1,g-.3),(x+1,g+10.8),(24,g+10.8),(24,g+5.8),(x-1,g+5.8)); poly('gnd',(x+6.2,g-1),(x+8.2,g-1),(x+8.2,g+10),(x+6.2,g+10))
    d.line([q(*i) for i in ((x+.3,g+1),(x+.3,g+4.35),(x+2.1,g+4.35),(x+2.1,g+1),(x+.3,g+1))],fill=col['loop'],width=7)
    for p in (((39.6,y-12.1),(37.9,y-12.1),(37,y-13),(37,y-20.55),(35.8,y-20.55)),((39.6,y-14.9),(37.8,y-14.9),(37.4,y-15.3),(37.4,y-21.2),(35.8,y-21.2))): d.line([q(*i) for i in p],fill=col['sense'],width=6)
r=Image.alpha_composite(a,o).convert('RGB').crop((X0-25,Y0-25,X1+25,Y1+25)); w,h=r.size; c=Image.new('RGB',(w+640,h),'white'); c.paste(r,(0,0)); d=ImageDraw.Draw(c); F=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',38)
for i,(k,t) in enumerate((('loop','Fast switching loop\nVIN, 100 nF, PGND'),('sw','Switch node, kept short'),('batt','Battery + at the bridge.\nBottom layer links it to the\nterminal and the 100 uF caps'),('gnd','Ground and heat copper,\nstitched to both planes'),('led','LED + and LED - paths'),('sense','Kelvin sense pair,\nshunt to amplifier'))):
    y=120+i*210; d.rectangle((w+40,y,w+100,y+60),fill=col[k][:3]); d.text((w+120,y),t,fill='black',font=F)
c.resize((c.width//2,c.height//2),Image.LANCZOS).save('renders/driver_paths.png')
