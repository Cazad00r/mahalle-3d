"""Overture Maps places kayıtlarını indirir: python3 tools/mekan_indir.py ham.json ; sonra tools/mekan_hazirla.py ham.json"""
import urllib.request,re,duckdb,json,sys,time
H='https://overturemaps-us-west-2.s3.us-west-2.amazonaws.com/'
def ls(prefix,delim=''):
    out=[];tok=''
    while True:
        u=H+'?list-type=2&prefix='+prefix+('&delimiter='+delim if delim else '')+(('&continuation-token='+urllib.request.quote(tok,safe='')) if tok else '')
        x=urllib.request.urlopen(u,timeout=60).read().decode()
        out+=re.findall(r'<Key>([^<]+)</Key>',x)+re.findall(r'<Prefix>([^<]+/)</Prefix>',x)
        m=re.search(r'<NextContinuationToken>([^<]+)<',x)
        if not m: return out
        tok=m.group(1)
rel=sorted(set(k for k in ls('release/','/') if re.match(r'release/\d',k)))[-1]
print(rel)
c=duckdb.connect()
c.execute("install httpfs;load httpfs;set enable_progress_bar=false")
import os
p=os.environ.get('HTTPS_PROXY','')
print('proxy',bool(p))
if p:
    c.execute("set http_proxy='%s'"%re.sub(r'https?://([^@/]*@)?','',p).rstrip('/'))
    m=re.match(r'https?://([^:@/]+):([^@/]+)@',p)
    if m: c.execute("set http_proxy_username='%s'"%m[1]);c.execute("set http_proxy_password='%s'"%m[2])
if os.environ.get('SSL_CERT_FILE'): c.execute("set ca_cert_file='%s'"%os.environ['SSL_CERT_FILE'])
f=[H+k for k in ls(rel+'theme=places/type=place/') if k.endswith('.parquet')]
print(len(f))
t=time.time()
W="bbox.xmin between 35.72402 and 35.93808 and bbox.ymin between 36.98027 and 37.07305"
r=c.execute(f"select names.primary n,basic_category c,addresses[1].freeform a,confidence q,bbox.xmin x,bbox.ymin y,sources from read_parquet({f}) where {W}").fetchall()
print(len(r),time.time()-t)
json.dump([list(map(lambda v:v if isinstance(v,(str,float,int,type(None))) else str(v),q)) for q in r],open(sys.argv[1],'w'),ensure_ascii=False)
for q in sorted(r,key=lambda q:-(q[3] or 0)): print(round(q[3] or 0,2),'|',q[0],'|',q[1],'|',q[2],'|',round(q[4],5),round(q[5],5))
