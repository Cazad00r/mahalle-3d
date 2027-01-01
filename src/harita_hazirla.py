# data/ -> build/map.json : harita ve bina izlerini oyunun okuduğu veriye çevirir
import json, math, os, sys
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import xml.etree.ElementTree as ET
r=ET.parse(ROOT+'/data/harita.osm').getroot()
N={n.get('id'):(float(n.get('lon')),float(n.get('lat'))) for n in r.findall('node')}
W={w.get('id'):w for w in r.findall('way')}
def nds(i): return [n.get('ref') for n in W[i].findall('nd')]
a,b=nds('993742565'),nds('993742567')
if a[-1]!=b[0]:
    if a[-1]==b[-1]: b=b[::-1]
    elif a[0]==b[0]: a=a[::-1]
    else: a,b=b,a
ring=[N[i] for i in a+b[1:]]
def inside(x,y,p):
    c=False;j=len(p)-1
    for i in range(len(p)):
        if (p[i][1]>y)!=(p[j][1]>y) and x<(p[j][0]-p[i][0])*(y-p[i][1])/(p[j][1]-p[i][1])+p[i][0]: c=not c
        j=i
    return c
# (0,0) = Orhan Ekinci x Hasan Cerit x Şehitler kavşağı; x doğu, z güney (z = -y)
sys.dont_write_bytecode=True; sys.path.insert(0,ROOT+'/tools')
from metreye_cevir import cevirici, merkez
_xy,_,_=cevirici(*merkez({k:(v[1],v[0]) for k,v in N.items()}))
def P(lo,la):
    x,y=_xy(la,lo); return [round(x,1),round(-y,1)]
hood=[P(*p) for p in ring]
hx=[p[0] for p in hood]; hz=[p[1] for p in hood]
def seg(p,a,b):
    dx,dz=b[0]-a[0],b[1]-a[1]; t=max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dz)/(dx*dx+dz*dz or 1)))
    return math.hypot(p[0]-a[0]-t*dx,p[1]-a[1]-t*dz)
def near(p,m): return inside(p[0],p[1],hood) or any(seg(p,hood[i],hood[i+1])<m for i in range(len(hood)-1))
out={'hood':hood,'C':[round((min(hx)+max(hx))/2,1),round((min(hz)+max(hz))/2,1)],'W':round((max(hx)-min(hx))/2+70),'H':round((max(hz)-min(hz))/2+70),'roads':[],'areas':[],'b':[],'water':[],'rail':[],'cevre':[],'cevre_yol':[]}
def tags(e): return {x.get('k'):x.get('v') for x in e.findall('tag')}
osmb=[]
SOKAK=json.load(open(ROOT+'/data/sokak_adlari.json',encoding='utf-8'))  # işletme adreslerinden çıkarıldı (OSM yol no -> ad)
for w in r.findall('way'):
    t=tags(w); ll=[N[n.get('ref')] for n in w.findall('nd') if n.get('ref') in N]; p=[P(*q) for q in ll]
    if len(p)<2 or 'boundary' in t: continue
    if 'highway' in t or 'waterway' in t or 'railway' in t:
        # 6 m adimlarla bol, yalniz mahalle cevresinde kalan parcalari al
        d=[p[0]]
        for a,b in zip(p,p[1:]):
            n=max(1,int(math.dist(a,b)//6)); d+=[[round(a[0]+(b[0]-a[0])*i/n,1),round(a[1]+(b[1]-a[1])*i/n,1)] for i in range(1,n+1)]
        parts=[[]]
        for q in d:
            if near(q,50): parts[-1].append(q)
            elif parts[-1]: parts.append([])
        # mahalle disindaki yol parcalari: sade cevre icin
        if t.get('highway') in('primary','secondary','tertiary','residential','unclassified','trunk'):
            f=[[]]
            for q in d:
                if not near(q,44): f[-1].append(q)
                elif f[-1]: f.append([])
            wd=9 if t['highway'] in('primary','secondary','tertiary','trunk') else 6.5
            out['cevre_yol']+=[{'w':wd,'p':s[::3]+[s[-1]]} for s in f if len(s)>1]
        for s in parts:
            if len(s)<2: continue
            if 'highway' in t: out['roads'].append({'t':t['highway'],'n':t.get('name') or SOKAK.get(w.get('id'),''),'p':s})
            elif 'railway' in t: out['rail'].append(s)
            elif t.get('tunnel')!='yes': out['water'].append(s)
        continue
    if not any(near(q,45 if t.get('building') else 5) for q in p): continue
    if t.get('building','no')!='no':
        kind='mosque' if t['building']=='mosque' else 'hospital' if t['building']=='hospital' else 'sports' if t['building']=='sports_hall' else 'culture' if t.get('amenity')=='community_centre' else ''
        osmb.append({'p':p[:-1],'k':kind,'n':t.get('name') or t.get('building:name',''),'l':int(t.get('building:levels',0)) or round(float(t.get('height',0))/3)})
    else:
        k=t.get('leisure') or t.get('landuse') or t.get('amenity')
        if k in('park','grass','pitch','cemetery','parking'): out['areas'].append({'t':k,'p':p})
for n in r.findall('node'):
    t=tags(n)
    if t.get('amenity')=='hospital':
        out['hosp']=P(*N[n.get('id')])
ms=[[P(*q) for q in m['r'][:-1]] for m in json.load(open(ROOT+'/data/binalar_microsoft.json',encoding='utf-8'))]
cen=lambda p:(sum(v[0] for v in p)/len(p),sum(v[1] for v in p)/len(p))
for p in ms:
    c=cen(p)
    if not near(c,45):
        out['cevre'].append(p); continue
    if any(inside(c[0],c[1],b['p']) or inside(*cen(b['p']),p) for b in osmb): continue
    out['b'].append({'p':p,'k':'','n':'','l':0})
def clear(p):
    # yola tasan bina izlerini yol kenarina kaydir
    WID={'primary':10,'trunk':10,'secondary':9,'tertiary':8,'unclassified':7,'residential':6.5,'living_street':5,'service':3.6,'construction':6}
    segs=[(a,b,WID[r['t']]/2+.7) for r in out['roads'] if r['t'] in WID for a,b in zip(r['p'],r['p'][1:])]
    c=cen(p); rad=max(math.dist(c,v) for v in p)+12
    segs=[s for s in segs if seg(c,s[0],s[1])<rad+s[2]]
    for it in range(8):
        worst=None
        pts=p+[[(a[0]+b[0])/2,(a[1]+b[1])/2] for a,b in zip(p,p[1:]+p[:1])]
        for a,b,m in segs:
            for v in pts:
                d=seg(v,a,b)
                if d<m and (not worst or m-d>worst[0]): worst=(m-d,a,b)
        if not worst: return p
        over,a,b=worst
        dx,dz=b[0]-a[0],b[1]-a[1]; l=math.hypot(dx,dz) or 1; nx,nz=-dz/l,dx/l
        if (c[0]-a[0])*nx+(c[1]-a[1])*nz<0: nx,nz=-nx,-nz
        p=[[round(v[0]+nx*(over+.1),1),round(v[1]+nz*(over+.1),1)] for v in p]; c=cen(p)
    return None
n0=len(out['b']); out['b']=[dict(b,p=q) for b in out['b'] if (q:=clear(b['p']))]
print('yol ustunde kalip cikarilan',n0-len(out['b']))
out['b']+=osmb
if 'hosp' in out:
    h=out['hosp']; c=[b for b in out['b'] if not b['k']]
    b=min(c,key=lambda b:math.dist(h,cen(b['p'])))
    if any(x['k']=='hospital' for x in out['b']):
        [x.update(n='Özel Çınar Hastanesi') for x in out['b'] if x['k']=='hospital']
    elif math.dist(h,cen(b['p']))<50: b['k']='hospital'; b['n']='Özel Çınar Hastanesi'
for w in r.findall('way'):   # hastane adı: alanın içindeki bina
    t=tags(w)
    if t.get('amenity')=='hospital' and t.get('name'):
        a=[P(*N[n.get('ref')]) for n in w.findall('nd') if n.get('ref') in N]
        for b in out['b']:
            if b['k']=='hospital' and not b['n'] and inside(*cen(b['p']),a): b['n']=t['name']
# --- gerçek işletmeler: en yakın, yola bakan cepheye yerleştir ---
def area2(p): return sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p)))
for b in out['b']:
    if area2(b['p'])<0: b['p']=b['p'][::-1]
rs=[(a,b,r['n'],r['t']) for r in out['roads'] if r['t'] not in('footway','path','track','steps','service') for a,b in zip(r['p'],r['p'][1:])]
edges=[]
for bi,b in enumerate(out['b']):
    if b['k'] in('mosque','hospital','sports','culture'): continue
    p=b['p']
    for i in range(len(p)):
        a,q=p[i],p[(i+1)%len(p)]; L=math.dist(a,q)
        if L<3.6: continue
        nx,nz=(q[1]-a[1])/L,-(q[0]-a[0])/L; m=((a[0]+q[0])/2+nx*3,(a[1]+q[1])/2+nz*3)
        near_=[(seg(m,s[0],s[1]),s[2]) for s in rs if abs(s[0][0]-m[0])<40 and abs(s[0][1]-m[1])<40]
        if not near_: continue
        d=min(near_)[0]
        if d<16: edges.append((bi,i,a,q,L,d,{n for e,n in near_ if e<18 and n}))
yer=json.load(open(ROOT+'/data/mekanlar.json',encoding='utf-8')); used={}; atla=[]; n_=0; seen=set()
import re
for y in sorted(yer,key=lambda y:-y['q']):
    q=P(*y['p'])
    if not near(q,45) or not y['k']: continue
    if y['k'] in('okul','akaryakit'):
        c=[b for b in out['b'] if not b['k'] and abs(area2(b['p'])/2)>250 and math.dist(cen(b['p']),q)<75]
        if y['k']=='okul' and c and not any(math.dist(cen(b['p']),q)<110 and b['k']=='okul' and b['n'].split()[:2]==y['n'].split()[:2] for b in out['b']):
            b=min(c,key=lambda b:math.dist(cen(b['p']),q)-abs(area2(b['p']))/80); b['k']='okul'; b['n']=y['n']
        continue
    key=re.sub(r'\W|ceyhan|özel|eczanesi|pharmacy','',y['n'].lower())
    if key in seen: continue
    best=None
    for e in edges:
        bi,i,a,z,L,d,names=e
        if out['b'][bi]['k']: continue
        dd=seg(q,a,z)
        if dd>38: continue
        cap=max(1,int(L/3.6)); 
        if len(used.get((bi,i),[]))>=cap: continue
        s=dd+d*.6+(0 if not y['s'] else -12 if y['s'] in names else 10 if names else 4)
        if best is None or s<best[0]: best=(s,e)
    if not best: atla.append((y['n'],y['s'],[round(v) for v in q])); continue
    bi,i,a,z,L,d,names=best[1]; t=((q[0]-a[0])*(z[0]-a[0])+(q[1]-a[1])*(z[1]-a[1]))/L/L
    seen.add(key); used.setdefault((bi,i),[]).append([round(max(0,min(1,t)),2),y['n'],y['k']]); n_+=1
for (bi,i),v in used.items(): out['b'][bi].setdefault('s',{})[i]=sorted(v)
print('yerleşmeyen',len(atla),atla)
print('gerçek işletme',n_,'okul',[b['n'] for b in out['b'] if b['k']=='okul'],'adlı yol',len({r['n'] for r in out['roads'] if r['n']}))
json.dump(out,open(ROOT+'/build/map.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
print(out['W'],out['H'],len(out['b']),len(out['roads']),len(out['water']),len(out['rail']),[(b['k'],b['n']) for b in out['b'] if b['k'] or b['n']])
