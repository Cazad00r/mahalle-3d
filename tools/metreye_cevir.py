#!/usr/bin/env python3
"""OSM dışa aktarımını (.osm XML ya da Overpass/OSM .json) meydan merkezli metreye çevirir.
  python3 tools/metreye_cevir.py [girdi] [çıktı]
x = doğu (+), y = kuzey (+), metre. Oyundaki eksen için z = -y.
Başlangıç noktası (0,0): Orhan Ekinci x Hasan Cerit x Şehitler bulvarları kavşağı (park yanı)."""
import gzip, json, math, os, sys
import xml.etree.ElementTree as ET
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# kavşağı oluşturan dört düğüm; ortalaması başlangıç noktası
MEYDAN = ['1284959099', '1284959160', '1284959443', '13355478521']
MEYDAN_YEDEK = (37.0178353, 35.8233980)   # girdi bu düğümleri içermiyorsa

def oku(yol):
    """-> düğümler {id:(lat,lon)}, öğeler [{tip,id,etiket,dugum|uye}]"""
    N, out = {}, []
    if yol.lower().endswith('.json'):
        d = json.load(open(yol, encoding='utf-8'))
        if 'elements' not in d: sys.exit('Bu dosya ham OSM JSON değil ("elements" yok).')
        for e in d['elements']:
            i, t = str(e['id']), e.get('tags', {})
            if e['type'] == 'node':
                N[i] = (e['lat'], e['lon'])
                if t: out.append({'tip': 'node', 'id': i, 'etiket': t, 'dugum': [i]})
            elif e['type'] == 'way':
                ds = [str(n) for n in e.get('nodes', [])]
                for k, g in enumerate(e.get('geometry') or []):      # "out geom" biçimi
                    if not g: continue
                    if k >= len(ds): ds.append(f'{i}#{k}')
                    N.setdefault(ds[k], (g['lat'], g['lon']))
                out.append({'tip': 'way', 'id': i, 'etiket': t, 'dugum': ds})
            else: out.append({'tip': 'relation', 'id': i, 'etiket': t, 'uye': [[m['type'], str(m['ref']), m.get('role', '')] for m in e.get('members', [])]})
    else:
        for e in ET.parse(gzip.open(yol) if yol.endswith('.gz') else yol).getroot():
            if e.tag not in ('node', 'way', 'relation'): continue
            i, t = e.get('id'), {x.get('k'): x.get('v') for x in e.findall('tag')}
            if e.tag == 'node':
                if e.get('lat') is None: continue
                N[i] = (float(e.get('lat')), float(e.get('lon')))
                if t: out.append({'tip': 'node', 'id': i, 'etiket': t, 'dugum': [i]})
            elif e.tag == 'way': out.append({'tip': 'way', 'id': i, 'etiket': t, 'dugum': [n.get('ref') for n in e.findall('nd')]})
            else: out.append({'tip': 'relation', 'id': i, 'etiket': t, 'uye': [[m.get('type'), m.get('ref'), m.get('role')] for m in e.findall('member')]})
    return N, out

def cevirici(lat0, lon0):
    """Yerel enine Merkatör (WGS84): ilçe ölçeğinde santimetre düzeyinde doğru."""
    a, e2 = 6378137.0, 6.69437999014e-3
    def yay(f):   # ekvatordan meridyen yayı
        e4, e6 = e2 * e2, e2 ** 3
        return a * ((1 - e2/4 - 3*e4/64 - 5*e6/256) * f - (3*e2/8 + 3*e4/32 + 45*e6/1024) * math.sin(2*f)
                    + (15*e4/256 + 45*e6/1024) * math.sin(4*f) - 35*e6/3072 * math.sin(6*f))
    f0 = math.radians(lat0); s0 = yay(f0); ep2 = e2 / (1 - e2)
    def P(lat, lon):
        f = math.radians(lat); n = a / math.sqrt(1 - e2 * math.sin(f) ** 2); t = math.tan(f) ** 2; c = ep2 * math.cos(f) ** 2
        A = math.radians(lon - lon0) * math.cos(f)
        return (round(n * (A + (1 - t + c) * A ** 3 / 6), 2),
                round(yay(f) - s0 + n * math.tan(f) * (A * A / 2 + (5 - t + 9*c + 4*c*c) * A ** 4 / 24), 2))
    w = 1 - e2 * math.sin(f0) ** 2
    return P, math.radians(a / math.sqrt(w) * math.cos(f0)), math.radians(a * (1 - e2) / w ** 1.5)

def merkez(N):
    """Meydanın enlem/boylamı; N = {düğüm no: (enlem, boylam)}"""
    m = [N[i] for i in MEYDAN if i in N]
    return (sum(p[0] for p in m) / 4, sum(p[1] for p in m) / 4) if len(m) == 4 else MEYDAN_YEDEK

def main():
    gir = sys.argv[1] if len(sys.argv) > 1 else ROOT + '/data/ceyhan.osm.gz'
    cik = sys.argv[2] if len(sys.argv) > 2 else ROOT + '/data/ceyhan_metre.json'
    N, el = oku(gir)
    lat0, lon0 = merkez(N)
    P, kx, ky = cevirici(lat0, lon0)
    ad = json.load(open(ROOT + '/data/sokak_adlari.json', encoding='utf-8'))
    eksik = 0
    for e in el:
        if 'dugum' in e:
            d = e.pop('dugum'); q = [P(*N[i]) for i in d if i in N]; eksik += len(d) - len(q); e['xy'] = q
        if e['tip'] == 'way' and e['id'] in ad and 'name' not in e['etiket']: e['ad_tahmin'] = ad[e['id']]
    json.dump({'merkez': {'lat': lat0, 'lon': lon0, 'aciklama': 'Orhan Ekinci x Hasan Cerit x Şehitler kavşağı'},
               'eksen': 'x=doğu, y=kuzey, metre', 'metre_derece': {'boylam': kx, 'enlem': ky},
               'kaynak': '© OpenStreetMap katkıcıları (ODbL)', 'ogeler': el},
              open(cik, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(f'merkez {lat0:.7f}, {lon0:.7f} | 1° boylam {kx:.1f} m, 1° enlem {ky:.1f} m')
    print(len(N), 'düğüm,', {t: sum(e["tip"] == t for e in el) for t in ('node', 'way', 'relation')}, '| dosyada olmayan düğüm:', eksik)
if __name__ == '__main__': main()
