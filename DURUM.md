# Durum: nerede kalındı

Son güncelleme: 01.01.2027

## Yapılanlar
1. İlk mobil prototip: tüm harita alanı, tahmini binalar.
2. Microsoft bina izleri eklendi (uydurma evlerin yerine).
3. Cumhuriyet'e özel bilgisayar sürümü: gerçek mahalle sınırı, 577 bina, Buğday Camii, hastane, kültür merkezi, spor salonu, kanal, demiryolu, uçma modu, gece/gündüz.
4. Görsel geliştirme: yükseltilmiş kaldırım/bordür, yaya geçidi, rögar, yama, kabartmalı dokular, tuğla/taş cephe, perdeli cam, bahçe duvarı, daha iyi araçlar, çalı/moloz, bulutlar.
5. Canlı dünya: ana caddelerde trafik (34 araç; öndekine ve oyuncuya göre yavaşlar), kaldırımlarda 110 yaya, yapraklı ağaçlar ve turunçgiller, çöp konteyneri, DUR levhası, durak, bank, çocuk parkı, demiryolu direkleri. Mahalle dışı sade silüet (`cevre`, `cevre_yol`). Kare hızı düşükse kalite kendiliğinden azalır (`adapt`).
6. Düzeltmeler: bölünmüş caddelere refüj (bordür, çim, çalı, palmiye), tek renk çatılar, arsalarda ot ve daha çok ağaç, bulut/gökyüzü kenar çizgisi, daha sıcak gün batımı.
7. Gerçekçilik ve canlılık: açık sıva tonları, duvarda kir/akıntı izi, camda ufuk yansıması, çıkma, çekme kat, çardak, çamaşır; ana caddede yan yana dükkânlar (dolu vitrin, tente, tabela, kepenk, tezgâh); dokulu palmiye, rüzgârda sallanan ağaçlar, kuş sürüleri, üretilmiş ortam sesleri (N), renk düzenleme. Uzak ayrıntılar çizilmiyor (sokakta ~4,3 → ~3,1 milyon üçgen).
8. **Gerçek veriler:** Overture Maps kayıtlarından 70 gerçek işletme (ad + yaklaşık yer) cephelere yerleşti, uydurma dükkân adları kaldırıldı. Sokak/cadde adları işletme adreslerinden çıkarıldı (`data/sokak_adlari.json`), mavi levhalar eklendi. 7 okul, iki cami, Özel Çınar Hastanesi, Üstün Apt. (30 m). Orhan Ekinci Bulvarı'nın karşı tarafı da ayrıntılı.
9. **Telefon sürümü:** aynı dosya cihazı kendisi tanır (`MOB`; adres sonuna `#mobil` / `#pc` yazarak zorlanır). Sol çubuk yürü/koş, sürükle bak, zıpla/uç düğmeleri, ☰ menü, dokununca büyüyen harita. Hafif ayar: ~0,65 milyon üçgen (PC ~3,1), daha kısa görüş, daha az araç/yaya, kare hızı düşerse kademeli azaltma (`adapt`). Test: `npm run test:mobil`.
10. Tüm Ceyhan'ın OSM verisi eklendi ve meydan merkezli metreye çevrildi (`data/ceyhan_metre.json`). Oyun da aynı merkeze ve hassas dönüşüme (WGS84, yerel enine Merkatör) geçirildi; yeni mahalleler doğrudan bu koordinatlarla eklenebilir.

## Bilinenler / eksikler
- Gerçek ekran kartlı bir bilgisayarda performans ve görünüm henüz doğrulanmadı (yalnızca başsız tarayıcı).
- Sokak adları yalnızca adres kayıtlarıyla desteklenenlerde var: Orhan Ekinci, Hasan Cerit, Yavuz Bülent Bakiler ve Şehitler bulvarları, Ebulfeyz Elçibey Cad., Prof. Dr. Kemal Dal Sk., 108/116/128/140. sokaklar (108 ve 128 tek kayda dayanıyor). Diğerleri sahibine sorulacak.
- İşletme kayıtları eski olabilir; tabela rengi/tasarımı, vitrin ve kat içi düzen tahmin. İşletme doğru binada ama yanlış dükkân gözünde olabilir.
- Kat sayıları, renkler, cepheler, sokak eşyaları, trafik ve yayalar tahmin/kurgu.
- Araçlar kavşakta birbirine yol vermez; yayalar araç beklemez.
- İmleç kilidi gömülü görüntüleyicide çalışmayabilir (sürükleyerek bakılır).
- Telefon sürümü yalnızca taklit edilen telefon ekranında denendi; gerçek telefonda akıcılık, ısınma ve bellek doğrulanmadı.

## YARIM KALAN İŞ: bütün Ceyhan'ı oyuna eklemek (01.01.2027)
Sahibi verdiği Ceyhan haritasının **tamamını** oyunda istiyor. İş veri aşamasında durduruldu; **oyun kodu henüz değişmedi**, çalışan oyun hâlâ yalnızca Cumhuriyet.

Hazır olanlar:
- `data/ceyhan_metre.json`: tüm yollar, alanlar, yapılar (metre, meydan merkezli).
- `data/binalar_microsoft.json.gz`: tüm kutudaki 19.832 bina izi. Her bina düz liste: [boylam,enlem,boylam,enlem,...] x 1.000.000, kapanış noktası yok. (Eski `binalar_microsoft.json` yalnızca Cumhuriyet çevresi; oyun şu an onu kullanıyor.)
- `tools/mekan_indir.py` artık tüm kutuyu indirir (2.095 kayıt). `mekan_hazirla.py` henüz uyarlanmadı: adresi bilinmeyenlerin yığıldığı noktalar (35.8123,37.0276), (35.8122,37.0285), (35.8174,37.0247) ve (35.8281,37.0171) elenmeli.

Önerilen yol (henüz yapılmadı):
1. Dünyayı ~200 m hücrelere böl; oyuncunun yakınındaki hücreleri ayrıntılı kur, uzaktakileri sade göster, uzaklaşınca bellekten sil. Hepsi birden kurulamaz: 612 bina bile ~3 milyon üçgen.
2. Hücre kurulumunu karelere yay (generator, kare başına ~5 ms), yoksa gezerken takılır.
3. Rastgeleliği bina konumuna bağla ki görünüm sabit kalsın; uzak ve yakın görünüm aynı kat/rengi kullansın.
4. Yollar, su ve alanlar tüm harita için tek seferde çizilebilir. Kaldırım, lamba, trafik ve yayalar yalnızca yerleşim içinde ve oyuncunun çevresinde.
5. Mini harita oyuncunun çevresini, büyük harita tüm ilçeyi göstermeli; mahalle adı `place` noktalarından ve sınır ilişkilerinden; "Git" listesi.
6. Ceyhan Nehri için `natural=water` alanları var; camiler (42) ve okullar OSM'de adlı.
7. Kamera yakın düzlemi uçarken büyütülmeli (uzakta yol titremesi); gölgelendirici gürültüsünde büyük koordinat hassasiyetine dikkat.

## Sıradaki adımlar
1. Proje sahibinden bilgisayarda akıcılık ve görünüm geri bildirimi.
2. Sahibinin çekeceği sokak fotoğraflarıyla (iki taraf, yol, köşe + haritadaki yer) bir sokağı bina bina gerçeğe benzetmek.
3. Sahibinden kapanan/değişen dükkânları ve eksik sokak adlarını öğrenip `data/` dosyalarını düzeltmek.
4. Cumhuriyet bitince diğer mahalleler.
5. Oyun mekanikleri (en son).
