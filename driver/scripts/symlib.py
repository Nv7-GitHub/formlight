"""Read KiCad symbols: s-expression parser, 'extends' flattening, pin positions."""
import os,re
K='/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols/'
J=os.path.expanduser('~/Documents/KiCad/10.0/3rdparty/symbols/com_github_CDFER_JLCPCB-Kicad-Library/')
HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Q(str): pass          # quoted string
def parse(t):
    st=[[]]
    for m in re.finditer(r'"((?:[^"\\]|\\.)*)"|([()])|([^\s()"]+)',t):
        if m.group(2)=='(': st.append([])
        elif m.group(2)==')': x=st.pop(); st[-1].append(x)
        elif m.group(3) is not None: st[-1].append(m.group(3))
        else: st[-1].append(Q(m.group(1)))
    return st[0][0]
def dump(x):
    if isinstance(x,list): return '('+' '.join(dump(i) for i in x)+')'
    return '"%s"'%x if isinstance(x,Q) else x
_c={}
def lib(n):
    if n not in _c:
        p=HERE+'/lib/driver.kicad_sym' if n=='driver' else J+n[4:]+'.kicad_sym' if n.startswith('PCM_') else K+n+'.kicad_sym'
        if not os.path.exists(p):   # KiCad 10 may split libraries into folders
            d=p.replace('.kicad_sym','.kicad_symdir'); r=[]
            for f in sorted(os.listdir(d)): r+=[s for s in parse(open(d+'/'+f).read()) if isinstance(s,list) and s[0]=='symbol']
            _c[n]={s[1]:s for s in r}
        else: _c[n]={s[1]:s for s in parse(open(p).read()) if isinstance(s,list) and s[0]=='symbol'}
    return _c[n]
def get(lid):
    l,n=lid.split(':',1); s=lib(l)[n]; e=[i for i in s if isinstance(i,list) and i[0]=='extends']
    if e:
        b=lib(l)[e[0][1]]; own={i[1]:i for i in s if isinstance(i,list) and i[0]=='property'}
        o=['symbol',Q(n)]
        for i in b[2:]:
            if i[0]=='property': o.append(own.pop(i[1],i))
            elif i[0]=='symbol': o.append(['symbol',Q(i[1].replace(e[0][1],n,1))]+i[2:])
            else: o.append(i)
        k=max(j for j,i in enumerate(o) if isinstance(i,list) and i[0]=='property')+1; o[k:k]=list(own.values()); s=o
    s=list(s); s[1]=Q(lid); return s
def pins(s):
    r={}
    for u in s:
        if isinstance(u,list) and u[0]=='symbol':
            unit=int(u[1].rsplit('_',2)[1])
            for p in u:
                if isinstance(p,list) and p[0]=='pin':
                    d={i[0]:i for i in p if isinstance(i,list)}
                    r[d['number'][1]]=(float(d['at'][1]),float(d['at'][2]),int(float(d['at'][3])),d['name'][1],p[1],unit,'hide' in d or 'hide' in p)
    return r
def props(s): return {i[1]:i[2] for i in s if isinstance(i,list) and i[0]=='property'}
