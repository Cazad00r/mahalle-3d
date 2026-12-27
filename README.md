# Mahalle 3D: Ceyhan / Cumhuriyet Mahallesi

Harita verisinden kurulan, birebir ölçekli (1 birim = 1 metre), gezilebilir 3D mahalle. Three.js, tek HTML dosyası.

## Çalıştırma
`dist/index.html` dosyasını bilgisayarda bir tarayıcıda aç (Three.js internetten iner). Olmazsa: `npm start` → http://localhost:8000

WASD yürü · Shift koş · Boşluk zıpla · Fare bak · F uç (C alçal) · M harita · G kalite · alttaki çubuk saat

Telefonda: sol çubuk yürü (sonuna kadar itince koşar) · sürükleyerek bak · haritaya dokun, yer seç · ☰ menü

## Derleme
`python3 build.py` (ek Python paketi gerekmez)

## Devam edecek yapay zekaya
Önce **[AGENTS.md](AGENTS.md)** (kurallar ve kod yapısı), sonra **[DURUM.md](DURUM.md)** (nerede kalındı) okunmalı.

## Veri ve lisans
- Yollar, alanlar, yapılar: © OpenStreetMap katkıcıları, ODbL
- Bina taban izleri: Microsoft GlobalMLBuildingFootprints, ODbL
- İşletme adları ve konumları: Overture Maps Foundation, places teması (overturemaps.org)
- Oyun içindeki atıf satırı kaldırılmamalı.
