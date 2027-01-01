# Projeyi devralan yapay zeka için talimatlar

## Proje sahibiyle çalışma
- Türkçe yaz, kısa ve sade anlat.
- Her değişiklikten sonra `DURUM.md` güncellenmeli.

## Proje sahibinin istekleri
1. Haritadaki her şeyi güzel ve ayrıntılı 3D tasarla; birebir ölçek. **Önce gezilebilir evren**, oyun mekanikleri sonra.
2. Şimdilik **yalnızca Cumhuriyet Mahallesi**. Diğer mahalleler sonra, aşama aşama.
3. **Bilgisayar ve telefon** birlikte çalışmalı (önce bilgisayar istendi, sonra telefon eklendi).
4. Motor seçimi serbest bırakıldı; Three.js seçildi (kurulumsuz, tarayıcıda test edilebilir). Godot ancak sahibi isterse.

## Kurallar
- Google Maps / Street View'dan veri veya görüntü çıkarma, ondan model üretme: Google şartları yasaklıyor.
- Uydurulan ayrıntıyı gerçekmiş gibi sunma. Gerçek olan: yol düzeni, mahalle sınırı, bina izleri (yaklaşık), haritada adı olan yapılar. İşletme ve sokak adları açık kayıtlardan. Tahmin: kat sayısı, renk, cephe, tabela tasarımı, araç, ağaç, durak, park eşyası, trafik, yaya.
- Sahibinin kendi çektiği fotoğraflar kullanılabilir; yüz ve plaka koyma, ev/kişi bilgisi ekleme (depo herkese açık olabilir).
- Atıf satırını (OSM, Microsoft, Overture) koru.

## Dosyalar
| Yol | İçerik |
|---|---|
| `src/oyun.html` | Oyunun tüm kodu (şablon; `__MAP__` yerine veri konur). **Düzenlenecek dosya bu.** |
| `src/harita_hazirla.py` | OSM + bina izlerini `build/map.json`'a çevirir; yola taşan binaları kaydırır/çıkarır |
| `data/harita.osm` | OpenStreetMap verisi (Overpass, 27.12.2026) |
| `data/ceyhan.osm.gz` | Tüm Ceyhan'ın OSM dışa aktarımı (sahibi verdi, 01.01.2027; ~19 x 10 km). Diğer mahalleler için kaynak |
| `data/ceyhan_metre.json` | Aynı veri metre olarak: (0,0) = Orhan Ekinci x Hasan Cerit x Şehitler kavşağı, x doğu, y kuzey (oyunda z = -y) |
| `tools/metreye_cevir.py` | Yukarıdaki dönüşüm (.osm, .osm.gz ya da OSM/Overpass .json) |
| `data/binalar_microsoft.json.gz` | Tüm Ceyhan'ın 19.832 bina izi (oyun henüz kullanmıyor; biçimi `DURUM.md`'de) |
| `data/binalar_microsoft.json` | Microsoft bina izleri (13.08.2026 sürümü; yükseklik yok) |
| `data/mekanlar.json` | Gerçek işletmeler: ad `n`, tür `k`, sokak `s`, konum `p` (Overture Maps, 16.12.2026). Kapanan/yanlış olanı buradan sil ya da düzelt |
| `data/sokak_adlari.json` | OSM yol no → sokak adı (işletme adreslerinden çıkarıldı) |
| `tools/mekan_indir.py`, `tools/mekan_hazirla.py` | İşletmeleri yeniden indirir / süzer (duckdb gerekir). Telefon, e-posta, kişi bilgisi alma |
| `tools/bina_indir.py` | Bina izlerini yeniden indirir |
| `tools/test_mobil.js` | Dokunmatik kontrol testi (dikey ve yatay) |
| `tools/test.js` | Başsız tarayıcı testi ve ekran görüntüleri |
| `dist/index.html` | Derlenmiş oyun. Elle düzenleme; `build.py` üretir |

## `src/oyun.html` bölümleri (sırayla)
dokular (canvas + normal map) → malzemeler → `put()` parça bazlı InstancedMesh → binalar (cephe, pencere, balkon, dükkân, çatı, cami) → zemin, yollar, kaldırım, yaya geçidi → çalı, ağaç, direk, araç → sokak eşyası → çevre silüeti → tabelalar, bulutlar → gün/saat ışığı → GTAO + bloom → kontroller → hareketli dünya (`life`) → mini harita → döngü ve otomatik kalite.

- Koordinatlar: x = doğu, z = güney, metre; (0,0) = Orhan Ekinci x Hasan Cerit x Şehitler kavşağı; dönüşüm `tools/metreye_cevir.py` içinde, `data/ceyhan_metre.json` ile aynı (z = -y). `M.C` mahalle kutusunun ortası (mini harita ve sınırlar için).
- Rastgelelik tohumlu (`rnd()`): araya yeni `rnd()` çağrısı eklemek sonraki görünümleri değiştirir.
- Tek bir binayı gerçeğine benzetmek için: binayı konumundan bulup kat/renk/cephe değerlerini ezen bir liste (ör. `data/duzeltmeler.json`) eklemek önerilir. Henüz yok.
- `window.__dbg`: test için (`go, time, fly, stop, frame, me, solids`).
- Three.js 0.160.0 sürümüne sabit.

## Teslim kontrolü
`python3 build.py && npm test && npm run test:mobil`, sonra ekran görüntülerine bak.
