import json,collections
e=json.load(open('build/erc.json')); v=[x for s in e['sheets'] for x in s['violations']]
print('ERC',len(v),dict(collections.Counter(x['type']+'/'+x['severity'] for x in v)))
for x in v[:4]: print('  ',x['description'],[i['description'][:80] for i in x['items']])
d=json.load(open('build/drc.json'))
for k in ('violations','unconnected_items','schematic_parity'):
    print('DRC',k,len(d[k]),dict(collections.Counter(x['type']+'/'+x['severity'] for x in d[k]))); seen=collections.Counter()
    for x in d[k]:
        seen[x['type']]+=1
        if seen[x['type']]<3: print('  ',x['description'],[(i['description'][:90],i['pos']) for i in x['items']])
