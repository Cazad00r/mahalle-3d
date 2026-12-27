#!/usr/bin/env python3
"""Overture Maps 'places' dökümünden (tools/mekan_indir.py çıktısı) data/mekanlar.json üretir.
Yalnızca tabelası olan işletme/kurumlar; telefon, e-posta, kişi bilgisi alınmaz."""
import json,re,sys,os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KIND={'food_and_beverage_store':'market','convenience_store':'market','superstore':'market','restaurant':'yemek','fast_food_restaurant':'yemek','casual_eatery':'tatli','cafe':'kafe','coffee_shop':'kafe',
'pharmacy_and_drug_store':'eczane','wellness_service':'kuafor','personal_or_beauty_service':'kuafor','fashion_and_apparel_store':'giyim','electronics_store':'elektronik','books_music_and_video_store':'kirtasiye',
'hardware_home_and_garden_store':'ev','department_store':'ev','flowers_and_gifts_store':'ev','shopping':'giyim','bank_or_credit_union':'banka','vision_or_eye_care_clinic':'giyim','animal_or_pet_service':'market','animal_and_pet_store':'market',
'specialty_school':'kurs','education':'kurs','place_of_learning':'kurs','educational_service':'kurs','real_estate_service':'emlak','technical_service':'elektronik','professional_service':'kirtasiye','arts_crafts_and_hobby_store':'kirtasiye',
'gym':'kurs','dental_clinic':'saglik','physical_medicine_and_rehabilitation':'saglik','specialized_medical_facility':'saglik','home_service':'ev','gas_station':'akaryakit'}
SCHOOL=re.compile(r'okulu|lisesi|İöo|orta okulu',re.I)
SKIP=re.compile(r'köyü|plaj|sitesi$|apt|apartman|evler|mah\.|emlak ofis|hukuk|avukat|sağırlar|marina|sahil|şantiye|inşaat|plaza$|psikolo|diş hekimi|fizyoterapist|^ceyhan emlak$|birkent|petrol ofisi$|konak$|muhasebe',re.I)
NOKTA={'coords':[(35.82807,37.01717),(35.81970,37.02234)]}
def street(a):
    if not a: return None
    a=re.sub(r'\s+',' ',a)
    m=re.search(r'(\d{2,4})\s*\.?\s*(?:sk|sok|sokak)\b',a,re.I)
    if m: return m.group(1)+'. Sokak'
    L=a.replace('İ','i').replace('I','ı').lower()
    for k,v in (('ekinci','Orhan Ekinci Bulvarı'),('ekici bl','Orhan Ekinci Bulvarı'),('hasan cerit','Hasan Cerit Bulvarı'),('elçibey c','Ebulfeyz Elçibey Caddesi'),('kemal dal','Prof. Dr. Kemal Dal Sokak'),('bakiler','Yavuz Bülent Bakiler Bulvarı'),
        ('sepet','Mehmet Sepetçioğlu Bulvarı'),('cemil meriç','Cemil Meriç Bulvarı'),('serdengeçti','Serdengeçti Bulvarı'),('adnan men','Adnan Menderes Bulvarı'),('sait akman','Sait Akman Caddesi'),('göğebakan','Şehit Gökmen Göğebakan Sokak'),('şehitler bul','Şehitler Bulvarı'),('şehitler blv','Şehitler Bulvarı')):
        if k in L: return v
    return None
# elle düzeltmeler: yazım ve mükerrer kayıt
AD={'Kasim Garipoglu Mesleki Teknik Ve Anadolu Lisesi':'Kasım Garipoğlu Mesleki ve Teknik Anadolu Lisesi','Ceyhan Cengiz Topelilkokulu':'Cengiz Topel İlkokulu','Mehmetçik İöo':'Mehmetçik İlköğretim Okulu','Ceyhan imamhatip ortaokulu':'Ceyhan İmam Hatip Ortaokulu','Yarsuvat Mesleki Ve Teknik Anadolu Lisesi':'Yarsuvat Mesleki ve Teknik Anadolu Lisesi','Camliyol Pharmacy':'Çamlıyol Eczanesi','Perla Firin':'Perla Fırın','Dogan havlucular':'Doğan Havlucular','PAŞA KEBAP':'Paşa Kebap'}
AT={'Ceyhan İMAM HATİP Ortaokulu','ceyhan ortaokulu','Ceyhan Ilkogretim Okulu','Dominos Pizza Ceyhan','Best Chicken Döner & Iskender'}
out=[]
for n,c,a,q,x,y,_ in json.load(open(sys.argv[1])):
    if not n or n in AT or (q or 0)<.55 or SKIP.search(n): continue
    n=AD.get(n,n)
    if any(abs(x-p[0])<.00012 and abs(y-p[1])<.0001 for p in NOKTA['coords']): continue   # adresi bilinmeyenlerin yığıldığı nokta
    k='okul' if SCHOOL.search(n) and not re.search('kurs|ana ?okul',n,re.I) else KIND.get(c)
    if re.search('eczane|pharmacy',n,re.I): k='eczane'
    if re.search('medikal',n,re.I): k='saglik'
    if not k: 
        if not street(a): continue
        k=None
    out.append({'n':re.sub(r'\s+',' ',n).strip(),'k':k,'s':street(a),'p':[round(x,6),round(y,6)],'q':round(q,2)})
json.dump(out,open(ROOT+'/data/mekanlar.json','w'),ensure_ascii=False,indent=0)
print(len(out),sum(1 for o in out if o['k']))
