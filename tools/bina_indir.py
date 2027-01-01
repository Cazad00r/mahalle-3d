#!/usr/bin/env python3
"""Microsoft GlobalMLBuildingFootprints bina izlerini tüm Ceyhan kutusu için hazırlar.
  python3 tools/bina_indir.py [inmiş_karo.csv.gz ...]   (dosya verilmezse internetten indirir)"""
import csv, gzip, io, json, os, sys, urllib.request
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B=(35.72402,36.98027,35.93808,37.07305)   # batı, güney, doğu, kuzey (data/ceyhan.osm.gz sınırı)
LIST='https://bfppub.blob.core.windows.net/%24web/2026-08-13/dataset-links.csv'
def kaynaklar():
    if sys.argv[1:]: return [gzip.open(f,'rt') for f in sys.argv[1:]]
    rows=list(csv.DictReader(io.StringIO(urllib.request.urlopen(LIST).read().decode())))
    return [gzip.open(io.BytesIO(urllib.request.urlopen(r['Url']).read()),'rt') for r in rows if r['Location']=='Turkey' and r['QuadKey'] in('122110232','122110233')]
out=[]
for f in kaynaklar():
    for line in f:
        g=json.loads(line)['geometry']
        if g['type']!='Polygon': continue
        r=g['coordinates'][0][:-1]; lo=sum(p[0] for p in r)/len(r); la=sum(p[1] for p in r)/len(r)
        if B[0]<=lo<=B[2] and B[1]<=la<=B[3]: out.append([round(v*1e6) for p in r for v in p])
gzip.GzipFile(ROOT+'/data/binalar_microsoft.json.gz','wb',9,mtime=0).write(json.dumps(out,separators=(',',':')).encode())
print(len(out),'bina')
