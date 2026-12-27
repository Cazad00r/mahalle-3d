#!/usr/bin/env python3
"""Microsoft GlobalMLBuildingFootprints'ten bina izlerini yeniden indirir (yalnızca gerekirse).
Alan adı: bfppub.z5.web.core.windows.net  |  liste: bfppub.blob.core.windows.net"""
import csv, gzip, io, json, os, urllib.request
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B=(35.8215,37.0105,35.8451,37.0262)   # batı, güney, doğu, kuzey
LIST='https://bfppub.blob.core.windows.net/%24web/2026-08-13/dataset-links.csv'
rows=csv.DictReader(io.StringIO(urllib.request.urlopen(LIST).read().decode()))
url=next(r['Url'] for r in rows if r['Location']=='Turkey' and r['QuadKey']=='122110232')
out=[]
for line in gzip.open(io.BytesIO(urllib.request.urlopen(url).read()),'rt'):
    d=json.loads(line); g=d['geometry']
    if g['type']!='Polygon': continue
    r=g['coordinates'][0]; lo=sum(p[0] for p in r)/len(r); la=sum(p[1] for p in r)/len(r)
    if B[0]<=lo<=B[2] and B[1]<=la<=B[3]: out.append({'r':r,'h':d.get('properties',{}).get('height',-1)})
json.dump(out,open(ROOT+'/data/binalar_microsoft.json','w'),separators=(',',':'))
print(len(out),'bina')
