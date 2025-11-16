# Gerekli kütüphaneler
from telethon.sync import TelegramClient, events
import datetime
import re
import asyncio
import os
import platform
import subprocess
# import winsound
import time
import sys
import signal


    # python "C:\Users\ermeyen\Desktop\ermisim\test\Python\hissetarayici.py"


# Telegram API bilgileri
api_kimlik = 25840424
api_ozet = '40402c70e16159b6573a99f9f29ff396'
telefon_numarasi = '+905050197665'

console_lock = asyncio.Lock()

# --- Mesaj Depolama Yapısı ---
# Özetlenecek hisse, haber ve görsel mesajlarını geçici olarak saklamak için liste
# Her bir öğe: {'hisseler': [...], 'sohbet_adi': '...', 'mesaj_metni': '...', 'zaman_damgasi': datetime nesnesi, 'kaynak_tipi': 'Hisse'/'Haber'/'Görsel', 'kaynak_adi': 'Telegram/Haber Kanalı Adı/Görsel Kanal Adı', 'gorsel_aciklamasi': '...'}
toplanan_ozet_mesajlari = []

# Dinlenecek kanal ID'leri (Negatif ID'ler genellikle kanal veya süper grup ID'sidir)
haber_kanallari_idleri = [
    -1001722795654, -1002118094598, -1001250903015, -1001455560128, -1001408655288, -1002430032429, -1001342000314, -1002474581192, -1001964768624, -1002262127466, -807366526, -1001900402036,-1001869363265,-1001958696337,-1001200089255,-1002426639373,-1002570549705
]

# Basit reklam anahtar kelime listesi (Geliştirilmesi gerekir)
reklam_kelimeleri = ["reklam", "kampanya", "indirim","çekiliş", "https", "link", "@", " Özel Oranlar", "Hisse! How are you?", "Hey there ", "and welcome to", "#akd", "#takas", "#derinlik", "#temel", "#teknik", "/akd", "/derinlik", "/takas", "/teknik", "/temel", "/teorik", "akd", "derinlik", "geçerli bir BIST kodu değil.", "Akd", "Derinlik", ]

def is_reklam(message_text):
    """
    Mesajın reklam olup olmadığını basit bir anahtar kelime kontrolü ile belirler.
    Daha karmaşık mantık buraya eklenebilir.
    """
    if message_text:
        message_text_lower = message_text.lower()
        for kelime in reklam_kelimeleri:
            if kelime in message_text_lower:
                return True
        if "http://" in message_text_lower or "https://" in message_text_lower:
            pass
    return False

# TelegramClient nesnesini oluştur (async versiyonu kullanıyoruz)
istemci = TelegramClient('oturum_adi', api_kimlik, api_ozet)

# Botun genel çalışma süresi (yeniden başlatma için)
YENIDEN_BASLATMA_SURESI_SN = 2420 # 40 dakika

# Özet raporu gönderme aralığı (20 dakika = 1200 saniye)
OZET_GONDERIM_ARALIGI_SN = 1200

# Ses dosyası yolu
SES_DOSYASI_YOLU = r"C:\Users\ermeyen\Downloads\borsamuzik.wav"

def gorsel_dosyasini_ac(dosya_yolu):
    """İndirilen görsel dosyasını işletim sisteminin varsayılan uygulamasıyla açar."""
    try:
        sistem = platform.system()
        if sistem == "Windows":
            os.startfile(dosya_yolu)
        elif sistem == "Darwin":  # macOS
            subprocess.run(["open", dosya_yolu])
        else:  # Linux ve diğerleri
            subprocess.run(["xdg-open", dosya_yolu])
    except Exception as e:
        print(f"⚠️ HATA: Görsel açılırken bir sorun oluştu: {e}")

def ses_cal():
    """Bildirim sesi çalar (dosya yoksa sessizce geçer)"""
    try:
        if os.path.exists(SES_DOSYASI_YOLU):
            winsound.PlaySound(SES_DOSYASI_YOLU, winsound.SND_FILENAME | winsound.SND_ASYNC)
    except Exception as e:
        print(f"⚠️ Ses çalınamadı: {e}")

# İzlenecek grup ID'leri (görsel indirme ve işleme için)
izlenen_gorsel_gruplari_kimlikleri = [-1002118094598, -1002430032429, -1001408497241, -807366526,-1002426639373]

# İndirilen görselin ve raporların gönderileceği hedef
gorsel_bildirim_hedef_kimlik = -1003403600103  # Grup ID'si
rapor_bildirim_hedef_kimlik = -1003403600103   # Grup ID'si
TOPIC_ID = 4  # Topic/thread ID'si
TOPIC_ID2 = 6  # Topic/thread ID'si
TOPIC_ID3 = 43  # Topic/thread ID'si

# Tüm BIST hisse senetleri (toplam 749 hisse)
bist_hisse_kodlari = [
    'A1CAP', 'A1YEN', 'ACSEL', 'ADESE', 'ADGYO', 'AEFES','EFES', 'AFYON', 'AGESA', 'AGHOL','ANADOLU GRUP',
    'AGROT', 'AGYO', 'AHGAZ','AHLATÇI', 'AHSGY','AHES', 'AKBNK', 'AKCNS', 'AKENR', 'AKFGY', 'AKFIS', 'AKFYE','AKFEN',
    'AKGRT', 'AKMGY', 'AKSEN', 'AKSGY', 'AKSUE', 'AKYHO', 'ALBRK','ALBARAKA', 'ALCAR',
    'ALCTL', 'ALFAS', 'ALKLC','ALTINKILIÇ', 'ALTINS1','ALTNY','ALTINAY', 'ALVES','GÜBRETAŞ','KONTROLMATİK',
    'ANGEN', 'ANHYT', 'ANSGR', 'ARASE', 'ARCLK','ARCELİK', 'ARDYZ','ARD YAZILIM', 'ARENA', 'ARMGD', 'ARTMS', 'THY','ARMADA','ARTEMİS',
    'ARZUM', 'ASELS', 'ASGYO','ASCE', 'ASTOR', 'ASUZU', 'ATAGY', 'ATAKP','ATAKEY', 'ATATP', 'ATEKS','ALFASOLAR',
    'ATSYH', 'AVGYO', 'AVHOL', 'AVOD', 'AVPGY', 'AVTUR', 'AYCES', 'AYDEM','BANVİT','BAREM AMBALAJ',
    'AYGAZ', 'AZTEK', 'BAGFS', 'BAHKM','BAHADIR KİMYA', 'BALAT', 'BALSU', 'BANVT', 'BARMA', 'BASCM','BAŞ ÇİMENTO',
    'BASGZ', 'BAYRK', 'BEGYO', 'BFREN', 'BIENY', 'BIGCH', 'BIGEN', 'BIMAS','BİNBİN','BİM','BİGCHEF','BAŞKENT GAZ',
    'BINBN', 'BINHO', 'BIOEN', 'BJKAS', 'BLCYT', 'BMSCH', 'BMSTL', 'BNTAS', 'BOBET','BORLEASE','ÇİMBETON',
    'BORLS', 'BORSK', 'BOSSA', 'BRKO', 'BRKSN', 'BRKVY', 'BRLSM', 'BRMEN', 'BRSAN','BORUSAN','BOR SEKER',
    'BRYAT', 'BSOKE', 'BTCIM', 'BUCIM', 'BULGS', 'BURCE', 'BURVA', 'BVSAN', 'BYDNR', 'CANTE','BATI SÖKE',
    'CASA', 'CATES', 'CCOLA', 'CELHA', 'CEMAS', 'CEMTS', 'CEMZY', 'CEOEM', 'CGCAM', 'CIMSA','CEM ZEYTİN','ÇİMSA',
    'CLEBI', 'CMBTN', 'CMENT', 'CONSE', 'COSMO', 'CRDFA', 'CRFSA', 'CUSAN', 'CVKMD', 'CWENE','ÇAĞDAŞ CAM','CARREFOURSA',
    'DAGHL', 'DAPGM', 'DARDL', 'DCTTR', 'DERHL', 'DESA', 'DESPC','CELEBİ','DARDANEL','DAGİ','MAVİ GİYİM SANAYİ',
    'DGATE', 'DGGYO', 'DGNMO', 'DIRIT', 'DITAS', 'DMRGD', 'DMSAS', 'DNISI', 'DOAS','DEMİR GIDA','DOGUS','DOĞUŞ',
    'DOBUR', 'DOCO', 'DOFER', 'DOGUB', 'DOHOL', 'DOKTA', 'DSTKF', 'DURDO', 'DURKN', 'DYOBY','DOĞAN HOLDİNG','DOGAN HOLDİNG','ALARKO HOLDİNG','ALARKO',
    'DZGYO', 'EBEBK', 'ECILC', 'ECZYT', 'EDATA', 'EFORC', 'EGEEN', 'EGEGY', 'EGEPO','EFOR ÇAY','ECZACIBAŞI',
    'EGGUB', 'EGPRO', 'EGSER', 'EKGYO', 'EKOS', 'EKSUN', 'ELITE', 'EMKEL', 'EMNIS','EGESERAMİK','EMLAK KONUT',
    'ENDAE', 'ENERY', 'ENJSA', 'ENKAI', 'ENSRI', 'ENTRA', 'EPLAS', 'ERBOS', 'ERCB', 'EREGL','EREĞLİ',
    'ERSU', 'ESCAR', 'ESCOM', 'ETILR', 'ETYAT', 'EUHOL', 'EUKYO', 'EUPWR', 'EUREN','EUROPOWER','EUROPEN','ETİLER',
    'EUYO', 'EYGYO', 'FLAP', 'FMIZP', 'FONET', 'FORMT', 'FORTE', 'FRIGO','FORMET','LİMAK',
    'FROTO', 'FZLGY', 'GARFA', 'GEDZA', 'GENIL', 'GENTS', 'GEREL', 'GESAN','FORT','FORD','FUZUL','GEN İLAÇ','GEDİZ AMBALAJ',
    'GIPTA', 'GLBMD', 'GLCVY', 'GLRMK', 'GLRYH', 'GLYHO', 'GMTAS', 'GOKNR', 'GOLTS', 'GOODY','GÜLERMAK','GÜLER YATIRIM','GÖKNUR','GÖLTAŞ','GOODYEAR',
    'GOZDE', 'GRNYO', 'GRSEL', 'GRTHO', 'GSDDE', 'GSDHO', 'GSRAY', 'GUBRF', 'GUNDG', 'GWIND','GÜRSEL','GUBRETAŞ','GÜNDOĞDU','GALATAWİND',
    'GZNMI', 'HALKB', 'HATEK', 'HATSN', 'HDFGS', 'HEKTS', 'HKTM', 'HLGYO', 'HOROZ','GEZİNOMİ','HALKBANK','HATSAN','HEDEF GİRİŞİM','HEKTAŞ',
    'HRKET', 'HTTBT', 'HUBVC', 'HUNER', 'HURGZ', 'ICBCT', 'ICUGS', 'IDGYO', 'IEYHO', 'IHAAS','HAREKET PROJE','HİTİT BİLGİSAYAR','IŞIKLAR ENERJİ',
    'IHEVA', 'IHGZT', 'IHLAS', 'IHLGM', 'IHYAY', 'IMASM', 'INGRM', 'INTEK','İHLASLAR',
    'INTEM', 'INVEO', 'INVES', 'IPEKE', 'ISATR', 'ISBTR', 'ISCTR', 'ISDMR', 'ISFIN','İSKENDERUN DEMİR','İŞ BANKASI',
    'ISGSY', 'ISGYO', 'ISKPL', 'ISKUR', 'ISYAT', 'IZENR', 'IZFAS', 'IZINV','İŞ GİRİŞİM','İZDEMİR ENERJİ',
    'IZMDC', 'JANTS', 'KAPLM', 'KAREL', 'KARTN', 'KATMR', 'KBORU', 'KCAER','KOCAER','KUZEY BORU','İZMİR DEMİR',
    'KCHOL', 'KERVN', 'KERVT', 'KFEIN', 'KIMMR', 'KLGYO', 'KLKIM', 'KLMSN','KOÇ HOLDİNG','KAFEİN','KALEKİM','KEREVİTAŞ',
    'KLNMA', 'KLRHO', 'KLSER', 'KLSYN', 'KLYPV', 'KMPUR', 'KNFRT', 'KOCMT', 'KONKA','KALESERAMİK','KALYON','KOÇ METALURJİ','KONYA KAĞIT','KONFURT',
    'KOPOL', 'KORDS', 'KOTON', 'KOZAA', 'KOZAL', 'KRDMA', 'KRDMB', 'KRDMD', 'KRGYO','KARDEMİR','KOZA POLYESTER',
    'KRONT', 'KRPLS', 'KRSTL', 'KRTEK', 'KRVGD', 'KSTUR', 'KTLEV', 'KTSKR', 'KUTPO', 'KUVVA','KATILIM EV','KRİSTAL KOLA','KERVAN GIDA','KOZAALTIN','KATILIMEV','KATILIMEVİM',
    'KUYAS', 'KZBGY', 'KZGYO', 'LIDFA', 'LILAK', 'LKMNH', 'LMKDC', 'LOGO','LİMAK','KIZILBÜK GYO',
    'LRSHO', 'LUKSK', 'LYDHO', 'LYDYE', 'MAALT', 'MACKO', 'MAGEN', 'MAKIM', 'MAKTK','MİGROS','SABANCI HOLDİNG','TEKFEN',
    'MARBL', 'MEDTR', 'MEGAP', 'MEGMT', 'MEKAG', 'MEPET', 'MERCN','MEGAMETAL','MEGA POLİETİLEN','MEDİTERA',
    'MERIT', 'MERKO', 'METUR', 'MGROS', 'MHRGY', 'MIATK', 'MMCAS', 'MNDRS', 'MNDTR','MİATEK','MENDERES TEKSTİL',
    'MOBTL', 'MOGAN', 'MOPAS', 'MPARK', 'MRGYO', 'MRSHL', 'MSGYO', 'MTRKS', 'MTRYO', 'MZHLD','MOBİLTEL','MEDİKALPARK',
    'NATEN', 'NETAS', 'NIBAS', 'NTGAZ', 'NTHOL', 'NUGYO', 'NUHCM', 'OBAMS', 'OBASE','NİĞBAŞ','OBAMAKARNA','NUH ÇİMENTO',
    'ODINE', 'OFSYM', 'ONCSM', 'ONRYT', 'ORCAY', 'OSMEN', 'OSTIM', 'OTKAR','OFİSYEM','ONUR YÜKSEK TEKNOLOJİ',
    'OYAKC', 'OYAYO', 'OYLUM', 'OYYAT', 'OZATD', 'OZGYO', 'OZKGY', 'OZRDN', 'OZSUB','ÖZATA',
    'OZYSR', 'PAGYO', 'PAMEL', 'PAPIL', 'PARSN', 'PASEU', 'PATEK', 'PCILT', 'PEHOL', 'PEKGY','ÖZYAŞAR','PASİFİK EURASİA','PASİFİK TEKNOLOJİ','PERA YATIRIM HOLDİNG','PEKER GYO',
    'PENGD', 'PETKM', 'PETUN', 'PGSUS', 'PINSU', 'PKART', 'PKENT', 'PLTUR', 'PNLSN','PETROKİMYA','PENGUEN GIDA','PEGASUS','PINAR SÜT','PINARSÜT',
    'PNSUT', 'POLHO', 'POLTK', 'PRDGS', 'PRKAB', 'PRKME', 'PRZMA', 'PSDTC', 'PSGYO', 'QNBFK','PARDUS','PERGAMON',
    'QNBTR', 'QUAGR', 'RALYH', 'RAYSG', 'REEDR', 'RGYAS', 'RNPOL', 'RODRG', 'RTALB', 'RUBNS','RAL YATIRIM','RUBENİS',
    'RUZYE', 'RYGYO', 'RYSAS', 'SAFKR', 'SAHOL', 'SAMAT', 'SANEL', 'SANFM', 'SANKO', 'SARKY',
    'SASA', 'SAYAS', 'SDTTR', 'SEGMN', 'SEGYO', 'SEKFK', 'SEKUR', 'SELGD', 'SELVA','SEDAT UZAY','SEDAT SAVUNMA','SEĞMEN GIDA','SEĞMEN KARDEŞLER','ŞEKERBANK','ŞEKER GYO',
    'SERNT', 'SEYKM', 'SILVR', 'SISE', 'SKBNK', 'SKTAS', 'SKYLP', 'SKYMD', 'SMART', 'SMRTG','SERANİT','ŞİŞECAM','SÖKTAŞ','ŞEKER YATIRIM MENKUL DEĞERLER','SMART GÜNEŞ',
    'SMRVA', 'SNGYO', 'SNICA', 'SNKRN', 'SNPAM', 'SONME', 'SRVGY','SÜMER VARLIK','SANİCA','SÖNMEZ PAMUK',
    'SUMAS', 'SUNTK', 'SURGY', 'SUWEN', 'TABGD', 'TARKM', 'TATEN', 'TATGD', 'TAVHL', 'TBORG','TUBORG','TAB GIDA','TAV HAVALİMANLARI',
    'TCELL', 'TCKRC', 'TDGYO', 'TEKTU', 'TEZOL', 'TGSAS', 'THYAO', 'TKFEN', 'TKNSA','TEKNOSA','KIRAÇ GALVANİZM','TÜRKCELL','TREND GYO',
    'TLMAN', 'TMPOL', 'TMSN', 'TNZTP', 'TOASO', 'TRCAS', 'TRGYO', 'TRILC', 'TSGYO', 'TSKB','TÜRK İLAÇ','TOFAŞ','TAPDİ OKSİGEN',
    'TSPOR', 'TTKOM', 'TTRAK', 'TUCLK', 'TUKAS', 'TUPRS', 'TUREX', 'TURGG', 'TURSG','TÜRK TELEKOM','TRABZONSPOR','TÜRK TRAKTÖR','TÜPRAŞ','ŞOK MARKET','GİMAT',
    'ULKER', 'ULUFA', 'ULUSE', 'ULUUN', 'VAKBN', 'VAKFN','VAKİF BANK','VANET GIDA','YÜKSELEN DEMİR','ZORLU ENERJİ',
    'VAKKO', 'VANGD', 'VBTYZ', 'VERTU', 'VERUS', 'VESBE', 'VESTL', 'VKFYO', 'VKGYO', 'VKING',
    'VRGYO', 'VSNMD', 'YAPRK', 'YATAS', 'YBTAS', 'YEOTK', 'YGGYO', 'YGYO','TERA','ORMA','BAKAMBALAJ','DEVA HOLDİNG',
    'YIGIT', 'YKBNK', 'YKSLN', 'YONGA', 'YUNSA', 'YYAPI', 'YYLGD', 'ZEDUR', 'ZOREN', 'ZRGYO','ALARK',
    'ADEL', 'ALGYO', 'ALKA', 'ALKIM', 'ANELE', 'ARSAN', 'ATLAS', 'AYEN', 'AYES', 'BAKAB', 'BERA','BRISA', 'DAGI', 'DENGE','DEVA', 'EDIP', 
    'EKIZ', 'ESEN', 'FADE', 'FENER', 'GARAN', 'GEDIK', 'KGYO', 'KENT', 'KONTR','LIDER', 'LINK', 'MANAS', 'MARKA','METRO', 'ODAS', 'ORGE', 'ORMA', 'OTTO', 'PENTA', 
    'SELEC', 'SODSN', 'SOKE', 'SOKM', 'UFUK', 'ULAS', 'UMPAS', 'UNLU', 'USAK', 'YAYLA','YİĞİT AKÜ','YİĞİTAKÜ','YIGIT AKÜ',
]

# Hisse kodu regex desenlerini oluştur
# Her hisse kodu için esnek eşleşme sağlanır (ekler veya küçük harf fark etmeksizin)
# Örnek: SASA, Sasa, SASAyı, SASAdan gibi kullanımları yakalar.
bist_hisse_regex = {hisse: re.compile(r'\b' + re.escape(hisse) + r'(?:sını|nın|yı|yi|yu|yü|dan|den|tan|ten|ye|ya|e|a|de|da|te|ta|lar|ler|lerim|larim|si|u|ü|ı|i)?\b', re.IGNORECASE) for hisse in bist_hisse_kodlari}

print(f"\n📊 Toplam Hisse Kodu Sayısı: {len(bist_hisse_kodlari)}")
print(f"📌 Örnek Hisse Kodları (İlk 10): {bist_hisse_kodlari[:10]}\n")
print("-" * 50)

# Engellenecek grup ID'leri listesi
engellenen_grup_kimlikleri = [7986287136, 7991185550, 1622082854, 7704383636, 1001849266702, 1001849266702, 1001959334099, 1001959334099 , -1001941937700,-1001359275965,7704383636,7400903857,7337864804,7771281478]

# Engellenen kelimeler veya ifadeler listesi
engellenen_kelime_listesi = ["işlem vermeden", "bildirimi saniyede alıyorum",
    "terazi", "Terazi" ,"TERAZİ","twitter", "facebook", "instagram", "telegram","youtube",
    "link", "http", "www", ".com", ".net", ".org", "üyelik", "abone","promosyon", "çekiliş","hediye","kampanya","indirim","kupon","reklam","çok önemli bir bilgi paylaştık", "hakında kismindan", "ulaşabilirsiniz", "1 saat sonra sileceğim",
    "@"," derinlik verisi alınıyor"," Piyasa Derinliği"," için derinlik verisi alınıyor...","için derinlik verisi alınıyor...",
    "https:","https","#akd verisi","#derinlik verisi"," #akd verisi","hissesi için Alış/Satış Analizi","Bu botu kullanabilmek için önce üç gruba da katılmalısınız.", "@","/derinlik","/akd","/takas","/temel","/teknik","için derinlik verisi getiriliyor",
    "hissesi için Teorik Analiz","Destek ve Direnç Seviyeleri","için derinlik verisi getiriliyor...","Günlük Aracı Kurum Dağılımı","#takas verisi","#akd verisi","#derinlik verisi","Yöneticilere bildirildi","SASA Grubumuza hoş geldiniz! Bol kazançlı, keyifli sohbetler dileriz. 💸",
    "Hoşgeldin Bonusu","bonus","Bonus","Bahis","bahis","BAHİS","günün maçları","Karşılaşmalar","süper oran","Karşılıklı Gol Olur","zirve oran","Zirve Oran","Kademe Analizi","Derinlik Analizi","için AKD verisi alınıyor..."," Özel Oranlar",
    "Hisse! How are you?","Hey there ","and welcome to","geçerli bir BIST kodu değil.","akd","Akd","Derinlik","derinlik","reklam", "kampanya", "indirim","kazan", "çekiliş","https","link","@"," Özel Oranlar","Hisse! How are you?","Hey there ","and welcome to","#akd","#takas",
    "#derinlik","#temel","#teknik","/akd","/derinlik","/takas","/teknik","/temel","/teorik","akd","derinlik","geçerli bir BIST kodu değil.","Akd","Derinlik","https","youtube.com","youtube.com/watch?v=","için teorik analiz verisi alınıyor...","verisi alınıyor...","herkes katılsın",
    "Teorik Eşleşme Verileri"," Fiyat İstatistikleri:","lot bekliyor!"," için fotoğraf hazırlanıyor...","verileri getiriliyor..."," için grafik oluşturuluyor...","KCHOL Teknik Analiz Grafiği","The following service messages will now be deleted in","birazdan silinecek"," En Yüksek Oranlar Ve Fırsatlar",
    "Güncel Giriş Adresimiz"," Sizleri Bekliyor!","/kademe","/Kademe","/KADEME","/islem","Teknik Analiz Grafiği","/grafik","Aylık Aracı Kurum Dağılımı","Takas Verisi"," İşlem süresi:","hissesi için Gerçekleşen İşlemler Analizi","Hissesi İçin Teorik Analiz",
    ]

# Link deseni için regex
baglanti_deseni = re.compile(r'http[s]?://(?:[a-zA-Z]|[0-9]|[-_@.&+]|[!*\(\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+')

@istemci.on(events.NewMessage(chats=izlenen_gorsel_gruplari_kimlikleri))
async def gorsel_mesaj_isleyici(event):
    """Belirtilen gruplarda görsel içeren yeni mesajları yakalar ve işler. Her zaman anlık bildirilir."""
    global toplanan_ozet_mesajlari # Özet listesine eklemek için global olarak tanımla

    try:
        mevcut_zaman = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        sohbet = await event.get_chat()
        sohbet_adi = sohbet.title if sohbet else str(event.chat_id)
        mesaj_metni = event.message.message or "<boş mesaj>"

        async with console_lock:
            print("\n" + "=" * 30 + " YENİ GÖRSEL " + "=" * 30)
            print(f"📅 Tarih: {mevcut_zaman}")
            print(f"📢 Gönderen Sohbet: {sohbet_adi}")
            print(f"💬 Mesaj: {mesaj_metni}")

        if event.photo:
            # Görsel anlık olarak gönderilecek
            indirilen_dosya_adi = f"goruntu_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}_{event.chat_id}_{event.id}.jpg"
            await istemci.download_media(event.media, indirilen_dosya_adi)
            async with console_lock:
                print(f"🖼️ Görsel başarıyla indirildi: {indirilen_dosya_adi}")
                print("⏳ Görsel indirildi, 10 saniye bekleniyor...")
            
            await asyncio.sleep(10)
            await asyncio.to_thread(gorsel_dosyasini_ac, indirilen_dosya_adi)

            gonderi_aciklamasi = (
                f"📅 Tarih: {mevcut_zaman}\n"
                f"📢 Sohbet: {sohbet_adi}\n"
                f"💬 Mesaj: {mesaj_metni}"
            )
            
            await istemci.send_file(
                gorsel_bildirim_hedef_kimlik, 
                indirilen_dosya_adi, 
                caption=gonderi_aciklamasi,
                reply_to=TOPIC_ID
            )
            
            async with console_lock:
                print(f"📤 Görsel ve açıklaması hedefe gönderildi.\n")
                ses_cal()
                print("🔊 Bildirim sesi çalındı.\n")
                
                # İndirilen görseli silme
                try:
                    os.remove(indirilen_dosya_adi)
                    print(f"🗑️ İndirilen görsel dosyası silindi: {indirilen_dosya_adi}")
                except Exception as file_error:
                    print(f"⚠️ HATA: Görsel dosyası silinirken sorun oluştu: {file_error}")
                
                print("-" * 70 + "\n")

            # Özet raporu için görsel bilgisini depola
            mesaj_bilgisi = {
                'hisseler': [], # Görselde doğrudan hisse kodu aranmıyorsa boş bırak
                'sohbet_adi': sohbet_adi,
                'mesaj_metni': mesaj_metni, # Görselin metin açıklaması (caption)
                'zaman_damgasi': datetime.datetime.now().astimezone(), # Anlık zaman damgası
                'kaynak_tipi': 'Görsel', # Tipi Görsel olarak işaretle
                'kaynak_adi': sohbet_adi, # Görselin geldiği sohbet adı
                'gorsel_dosya_adi': indirilen_dosya_adi # Görselin dosya adı (rapor için referans)
            }
            toplanan_ozet_mesajlari.append(mesaj_bilgisi)
            async with console_lock:
                print("📝 Görsel bilgisi özet raporu için depolandı.")
                print("-" * 70 + "\n")

        else:
            async with console_lock:
                print("⚠️ Bu mesaj bir görsel içermiyor.\n")

    except Exception as e:
        async with console_lock:
            print(f"🚨 HATA: Görsel yakalama sırasında bir sorun oluştu: {e}\n")

@istemci.on(events.NewMessage)
async def mesaj_isleyici(event):
    """
    Gelen her yeni mesajı işler. Hisse kodu içeriyorsa hem anlık bildirir hem de özet için depolar.
    Bu işleyici, haber kanallarından (haber_kanallari_idleri) gelmeyen mesajları ele alır.
    """
    global toplanan_ozet_mesajlari # Listeyi güncellemek için global olarak tanımla

    try:
        sohbet = await event.get_chat()
        sohbet_kimlik = getattr(sohbet, 'id', None)

        # Eğer mesaj engellenen bir gruptan geliyorsa veya haber kanalı ise (haber işleyiciye bırak)
        if sohbet_kimlik in engellenen_grup_kimlikleri or sohbet_kimlik in haber_kanallari_idleri:
            return # Bu mesajı ana işleyici değil, ilgili diğer işleyiciler ele alacak

        gelen_mesaj_metni = event.message.message
        if not gelen_mesaj_metni:
            return

        gelen_mesaj_kucuk = gelen_mesaj_metni.lower()
        for kelime in engellenen_kelime_listesi:
            if kelime.lower() in gelen_mesaj_kucuk:
                return

        if baglanti_deseni.search(gelen_mesaj_metni):
            async with console_lock:
                print("\n🚫 LÜTFEN LİNK PAYLAŞMAYINIZ 🚫\n" + "-" * 70 + "\n")
            return

        sohbet_adi = getattr(sohbet, 'title', str(sohbet_kimlik) if hasattr(sohbet, 'id') else 'Özel Mesaj')
        mesaj_zaman_damgasi = event.message.date
        yerel_zaman_damgasi = mesaj_zaman_damgasi.astimezone()
        tarih_metni = yerel_zaman_damgasi.strftime("%d.%m.%Y")
        saat_metni = yerel_zaman_damgasi.strftime("%H:%M:%S")

        eslesen_hisse_kodlari = []
        gelen_mesaj_buyuk = gelen_mesaj_metni.upper() # Regex büyük/küçük harf duyarlı olmasa da hisse kodları genellikle büyük harf olduğu için tutarlı olur

        for hisse_kodu, regex_pattern in bist_hisse_regex.items():
            if regex_pattern.search(gelen_mesaj_buyuk):
                eslesen_hisse_kodlari.append(hisse_kodu)
        
        eslesen_hisse_kodlari = sorted(list(set(eslesen_hisse_kodlari))) # Tekrarları kaldırıp sırala

        if eslesen_hisse_kodlari:
            # Hisse kodu bulundu, hem anlık bildirim gönder hem de özet için depola
            eslesen_hisse_listesi_str = ', '.join(eslesen_hisse_kodlari)
            telegram_bildirim_metni = f"🔔 **HİSSE BİLDİRİMİ** 🔔\n\n" \
                                       f"📈 **Hisseler:** {eslesen_hisse_listesi_str}\n" \
                                       f"👥 **Sohbet:** {sohbet_adi}\n" \
                                       f"📅 **Mesaj Tarihi:** {tarih_metni}\n" \
                                       f"⏰ **Mesaj Saati:** {saat_metni}\n"

            if len(gelen_mesaj_metni) > 400:
                telegram_bildirim_metni += f"\n📝 **Mesaj:** BU MESAJ ÇOK UZUN"
                async with console_lock:
                    print("\n" + "*" * 30 + " HİSSE MESAJI (UZUN & ANLIK) " + "*" * 30)
                    print(f"📈 Hisseler: {eslesen_hisse_listesi_str}")
                    print(f"📢 Gönderen Sohbet: {sohbet_adi}")
                    print(f"📅 Mesaj Tarihi: {tarih_metni} - {saat_metni}")
                    print("⚠️ Mesaj çok uzun.")
            else:
                telegram_bildirim_metni += f"\n📝 **Mesaj:**\n{gelen_mesaj_metni}"
                async with console_lock:
                    print("\n" + "*" * 30 + " HİSSE MESAJI (ANLIK) " + "*" * 30)
                    print(f"📈 Hisseler: {eslesen_hisse_listesi_str}")
                    print(f"📢 Gönderen Sohbet: {sohbet_adi}")
                    print(f"📅 Mesaj Tarihi: {tarih_metni} - {saat_metni}")
                    print(f"💬 Mesaj: {gelen_mesaj_metni}")

            await istemci.send_message(
                gorsel_bildirim_hedef_kimlik, 
                telegram_bildirim_metni,
                reply_to=TOPIC_ID
            )
            
            async with console_lock:
                print("📤 Anlık bildirim 'Mevzu Ekonomi Grubuna'a gönderildi.")
                ses_cal()
                print("🔊 Anlık bildirim sesi çalındı.\n")
                print("-" * 70 + "\n")

            # Mesajı özet için depola
            mesaj_bilgisi = {
                'hisseler': eslesen_hisse_kodlari,
                'sohbet_adi': sohbet_adi,
                'mesaj_metni': gelen_mesaj_metni,
                'zaman_damgasi': yerel_zaman_damgasi,
                'kaynak_tipi': 'Hisse', # Yeni alan: Mesajın tipi
                'kaynak_adi': 'Telegram (Genel Sohbet)' # Yeni alan: Kaynak adı
            }
            toplanan_ozet_mesajlari.append(mesaj_bilgisi)
            async with console_lock:
                print("📝 Hisse mesajı özet raporu için depolandı.")
                print("-" * 70 + "\n")

    except Exception as e:
        async with console_lock:
            print(f"🚨 HATA: Genel hisse mesajı işleme sırasında bir sorun oluştu: {e}\n")


# --- Periyodik Özetleme Fonksiyonu ---
async def gonder_ozet_raporu():
    """
    toplanan_ozet_mesajlari listesindeki hisse, haber ve görsel mesajlarını özetler
    ve Telegram'a gönderir. Uzun mesajları parçalara böler. Ardından listeyi temizler.
    """
    global toplanan_ozet_mesajlari

    if not toplanan_ozet_mesajlari:
        async with console_lock:
            print(f"[{datetime.datetime.now().strftime('%H:%M:%S')}] 📊 Özet raporu için yeni mesaj bulunmuyor.")
        return
    
    async with console_lock:
        print(f"[{datetime.datetime.now().strftime('%H:%M:%S')}] 📊 Özet raporu hazırlanıyor...")
        ses_cal()

    # Hisse sayımları için sözlük
    hisse_sayimlari = {}
    # Haber metinleri için liste
    haber_metinleri = []
    # Görsel bilgileri için liste
    gorsel_bilgileri = []

    for mesaj in toplanan_ozet_mesajlari:
        if mesaj['kaynak_tipi'] == 'Haber':
            haber_metinleri.append({
                'sohbet_adi': mesaj['sohbet_adi'],
                'mesaj_metni': mesaj['mesaj_metni'],
                'zaman_damgasi': mesaj['zaman_damgasi'].strftime('%H:%M')
            })
        elif mesaj['kaynak_tipi'] == 'Hisse':
            for hisse in mesaj['hisseler']:
                hisse_sayimlari[hisse] = hisse_sayimlari.get(hisse, 0) + 1
        elif mesaj['kaynak_tipi'] == 'Görsel':
            gorsel_bilgileri.append({
                'sohbet_adi': mesaj['sohbet_adi'],
                'mesaj_metni': mesaj['mesaj_metni'], # Görselin açıklaması (caption)
                'zaman_damgasi': mesaj['zaman_damgasi'].strftime('%H:%M'),
                'gorsel_dosya_adi': mesaj.get('gorsel_dosya_adi', '') # Görselin yolu
            })

    # Özet bölümlerini oluşturalım
    mesaj_parcalari = []
    
    # Ana başlık (her zaman ilk mesajda olacak)
    ana_baslik = f"📈 **GÜNCEL 20 DAKİKALIK HABER VE HİSSE RAPORU** 📈\n"
    ana_baslik += f"📅 Tarih: {datetime.datetime.now().strftime('%d.%m.%Y %H:%M')}\n"
    ana_baslik += f"--- Son {OZET_GONDERIM_ARALIGI_SN // 60} dakikadaki gelişmeler ---\n\n"

    # İlk parçayı ana başlıkla başlat
    mevcut_mesaj = ana_baslik

    # Haberleri ekle
    if haber_metinleri:
        haber_bolumu = "📰 **SON HABERLER**\n"
        for i, haber in enumerate(haber_metinleri):
            words = haber['mesaj_metni'].split()
            display_text = ' '.join(words[:30])
            if len(words) >= 25:
                display_text += '...'

            haber_satiri = f" - 👥 {haber['sohbet_adi']} ({haber['zaman_damgasi']}): {display_text}\n\n"
            
            # Eğer bu satırı eklemek mesajı çok uzun yapacaksa, mevcut mesajı kaydet ve yeni bir mesaj başlat
            if len(mevcut_mesaj + haber_bolumu + haber_satiri) > 3800:  # Telegram limit 4096, güvenlik için 3800
                if haber_bolumu.strip() != "📰 **SON HABERLER**":  # Eğer haber bölümünde en az bir haber varsa
                    mevcut_mesaj += haber_bolumu + "\n"
                mesaj_parcalari.append(mevcut_mesaj.strip())
                mevcut_mesaj = f"📈 **Rapor Devamı ({len(mesaj_parcalari) + 1}/{len(mesaj_parcalari) + 2})** 📈\n\n"
                haber_bolumu = "📰 **SON HABERLER (devam)**\n"
            
            haber_bolumu += haber_satiri
        
        mevcut_mesaj += haber_bolumu + "\n"

    # Görsel bilgilerini ekle
    if gorsel_bilgileri:
        gorsel_bolumu = "🖼️ **SON GÖRSEL PAYLAŞIMLARI**\n"
        for i, gorsel in enumerate(gorsel_bilgileri):
            display_text = gorsel['mesaj_metni'].strip()
            if not display_text:
                display_text = "Açıklama yok."
            words = display_text.split()
            display_text = ' '.join(words[:10])
            if len(words) >= 10:
                display_text += '...'

            gorsel_satiri = f" - 🖼️ {gorsel['sohbet_adi']} ({gorsel['zaman_damgasi']}): {display_text}\n"
            if gorsel.get('gorsel_dosya_adi'):
                gorsel_satiri += f"    (Görsel için Mevzu Ekonomi Bot'un Medya Kısmına bakınız.)\n"
            
            # Eğer bu satırı eklemek mesajı çok uzun yapacaksa, mevcut mesajı kaydet ve yeni bir mesaj başlat
            if len(mevcut_mesaj + gorsel_bolumu + gorsel_satiri) > 3800:
                if gorsel_bolumu.strip() != "🖼️ **SON GÖRSEL PAYLAŞIMLARI**":
                    mevcut_mesaj += gorsel_bolumu + "\n"
                mesaj_parcalari.append(mevcut_mesaj.strip())
                mevcut_mesaj = f"📈 **Rapor Devamı ({len(mesaj_parcalari) + 1}/{len(mesaj_parcalari) + 2})** 📈\n\n"
                gorsel_bolumu = "🖼️ **SON GÖRSEL PAYLAŞIMLARI (devam)**\n"
            
            gorsel_bolumu += gorsel_satiri
        
        mevcut_mesaj += gorsel_bolumu + "\n"

    # Hisse sayımlarını ekle
    if hisse_sayimlari:
        hisse_bolumu = "📊 **HİSSE GEÇİŞ SAYILARI**\n"
        for hisse, sayim in sorted(hisse_sayimlari.items(), key=lambda item: item[1], reverse=True):
            hisse_satiri = f" - **{hisse}**: {sayim} kez bahsedildi.\n"
            
            # Eğer bu satırı eklemek mesajı çok uzun yapacaksa, mevcut mesajı kaydet ve yeni bir mesaj başlat
            if len(mevcut_mesaj + hisse_bolumu + hisse_satiri) > 3800:
                if hisse_bolumu.strip() != "📊 **HİSSE GEÇİŞ SAYILARI**":
                    mevcut_mesaj += hisse_bolumu + "\n"
                mesaj_parcalari.append(mevcut_mesaj.strip())
                mevcut_mesaj = f"📈 **Rapor Devamı ({len(mesaj_parcalari) + 1}/{len(mesaj_parcalari) + 2})** 📈\n\n"
                hisse_bolumu = "📊 **HİSSE GEÇİŞ SAYILARI (devam)**\n"
            
            hisse_bolumu += hisse_satiri
        
        mevcut_mesaj += hisse_bolumu + "\n"

    # Son mesajı da ekle
    if mevcut_mesaj.strip():
        mesaj_parcalari.append(mevcut_mesaj.strip())

    # Tüm mesaj parçalarının başlıklarını güncelle (toplam sayı belli olunca)
    toplam_mesaj_sayisi = len(mesaj_parcalari)
    for i in range(len(mesaj_parcalari)):
        if i == 0:
            # İlk mesajın başlığını değiştir
            if toplam_mesaj_sayisi > 1:
                mesaj_parcalari[i] = mesaj_parcalari[i].replace(
                    "📈 **GÜNCEL 20 DAKİKALIK HABER VE HİSSE RAPORU** 📈",
                    f"📈 **GÜNCEL 20 DAKİKALIK HABER VE HİSSE RAPORU (1/{toplam_mesaj_sayisi})** 📈"
                )
        else:
            # Diğer mesajların başlıklarını güncelle
            mesaj_parcalari[i] = mesaj_parcalari[i].replace(
                f"📈 **Rapor Devamı ({i + 1}/{i + 2})** 📈",
                f"📈 **Rapor Devamı ({i + 1}/{toplam_mesaj_sayisi})** 📈"
            )

    # Mesajları sırayla gönder
    try:
        for i, mesaj_parcasi in enumerate(mesaj_parcalari):
            await istemci.send_message(
                rapor_bildirim_hedef_kimlik, 
                mesaj_parcasi,
                reply_to=TOPIC_ID3
            )
            async with console_lock:
                print(f"[{datetime.datetime.now().strftime('%H:%M:%S')}] 📤 Özet raporu parçası {i+1}/{toplam_mesaj_sayisi} gönderildi.")
            
            # Mesajlar arasında kısa bir bekleme (rate limiting için)
            if i < len(mesaj_parcalari) - 1:
                await asyncio.sleep(1)
                
        async with console_lock:
            print(f"[{datetime.datetime.now().strftime('%H:%M:%S')}] ✅ Tüm özet raporu parçaları başarıyla gönderildi.")
            
    except Exception as e:
        async with console_lock:
            print(f"🚨 HATA: Özet raporu gönderilirken bir sorun oluştu: {e}\n")

    toplanan_ozet_mesajlari.clear()
    async with console_lock:
        print(f"[{datetime.datetime.now().strftime('%H:%M:%S')}] 🧹 Depolanan özet mesajları temizlendi.\n")


async def ana_async_fonksiyon():
    """Botun async işlemleri başlatan ve yöneten ana fonksiyon."""
    # Kullanıcı girişini yap
    print("Telegram hesabınıza giriş yapılıyor...")
    await istemci.start(phone=telefon_numarasi)
    print("\n" + "=" * 30 + " BOT BAŞLATILDI " + "=" * 30)
    print(f"Bot çalışıyor... Her {OZET_GONDERIM_ARALIGI_SN // 60}-dakikada bir özet raporu gönderecek. CTRL+C ile durdurun.\n")

    # Özet raporunu düzenli olarak gönderecek görevi başlat (her 20 dakikada bir)
    ozet_gorevi = asyncio.create_task(periyodik_tarama(gonder_ozet_raporu, OZET_GONDERIM_ARALIGI_SN))

    try:
        # istemciyi sonsuza kadar çalıştır (veya bir hata oluşana kadar)
        # Bu süre botun kendini yeniden başlatma süresidir, rapor zamanlamasını etkilemez.
        await istemci.run_until_disconnected()
    except Exception as e:
        async with console_lock:
            print(f"\n🚨 Bot çalışırken beklenmedik bir hata oluştu: {e}")
            try:
                await istemci.disconnect()
            except:
                pass

    # Bot normalde buraya gelmez, sadece CTRL+C veya hata durumunda gelir
    ozet_gorevi.cancel()
    try:
        await ozet_gorevi
    except asyncio.CancelledError:
        async with console_lock:
            print("Özet raporu görevi iptal edildi.")

    async with console_lock:
        print("\n🔌 İstemci bağlantısı kesildi. Bot kapatılıyor.")

    # Botu yeniden başlatma (eğer buraya bir hata veya manuel kapatma dışında gelirse)
    python_calistirici_yolu = sys.executable
    betik_dosya_yolu = os.path.abspath(__file__)
    async with console_lock:
        print(f"🔄 Betik yeniden başlatılıyor: {python_calistirici_yolu} {betik_dosya_yolu}")
    os.execv(python_calistirici_yolu, [python_calistirici_yolu, betik_dosya_yolu] + sys.argv[1:])


def ana_fonksiyon():
    """Betiğin giriş noktası. Sinyal işleyiciyi ayarlar ve async döngüyü başlatır."""
    def sinyal_isleyici(sinyal, cerceve):
        print("\n👋 Ctrl+C algılandı! Bot kapatılıyor...")
        try:
            olay_dongusu = asyncio.get_running_loop()
            olay_dongusu.stop() # Bu, asyncio.run() fonksiyonunun tamamlanmasını sağlar
        except RuntimeError:
            print("Durdurulacak bir asyncio döngüsü bulunamadı.")

    signal.signal(signal.SIGINT, sinyal_isleyici)

    asyncio.run(ana_async_fonksiyon())
    print("Asyncio döngüsü sona erdi. Betik tamamen kapandı.")

@istemci.on(events.NewMessage(chats=haber_kanallari_idleri))
async def haber_metin_isleyici(event):
    """
    Belirtilen haber kanallarından gelen mesajları işler.
    Haber metinlerini her zaman anlık olarak gönderir ve özet için depolar.
    """
    global toplanan_ozet_mesajlari # Listeyi güncellemek için global olarak tanımla

    try:
        chat = await event.get_chat()
        chat_title = getattr(chat, 'title', 'Bilinmeyen Kanal')
        chat_id = chat.id

        message_text = event.message.message
        if not message_text:
            return

        gelen_mesaj_kucuk = message_text.lower()
        for kelime in engellenen_kelime_listesi:
            if kelime.lower() in gelen_mesaj_kucuk:
                return

        if is_reklam(message_text):
            return

        mesaj_zaman_damgasi = event.message.date
        yerel_zaman_damgasi = mesaj_zaman_damgasi.astimezone()
        tarih_metni = yerel_zaman_damgasi.strftime("%d.%m.%Y")
        saat_metni = yerel_zaman_damgasi.strftime("%H:%M:%S")

        # Bu işleyici tüm haber metinlerini anlık olarak iletecek
        telegram_haber_bildirimi = (
            f"📰 **YENİ HABER İÇERİĞİ** 📰\n\n"
            f"Kaynak: {chat_title} ({chat_id})\n"
            f"📅 Tarih: {tarih_metni}\n"
            f"⏰ Saat: {saat_metni}\n\n"
            f"📝 Mesaj:\n{message_text}"
        )

        async with console_lock:
            print(f"--- HABER İÇERİĞİ (ANLIK) ---")
            print(f"Kaynak: {chat_title} ({chat_id})")
            print(f"Tarih/Saat: {tarih_metni} {saat_metni}")
            print(f"Mesaj: {message_text[:200]}...")
            print(f"📤 Haber içeriği hedefe gönderiliyor: {gorsel_bildirim_hedef_kimlik}")
            ses_cal()
            print("🔊 Bildirim sesi çalındı.\n")
            print("-" * 70)
        
        await istemci.send_message(
            gorsel_bildirim_hedef_kimlik, 
            telegram_haber_bildirimi,
            reply_to=TOPIC_ID2
        )

        # Haber metnini özet için depola
        eslesen_hisse_kodlari = [] # Haber metinlerinden hisse kodu aranmıyorsa boş bırakıyoruz hisseleri
        
        mesaj_bilgisi = {
            'hisseler': eslesen_hisse_kodlari,
            'sohbet_adi': chat_title,
            'mesaj_metni': message_text,
            'zaman_damgasi': yerel_zaman_damgasi,
            'kaynak_tipi': 'Haber', # Yeni alan: Mesajın tipi
            'kaynak_adi': 'Telegram (Haber Kanalı)' # Yeni alan: Kaynak adı
        }
        toplanan_ozet_mesajlari.append(mesaj_bilgisi)
        async with console_lock:
            print("📝 Haber içeriği özet raporu için depolandı.")
            print("-" * 70)

    except Exception as e:
        async with console_lock:
            print(f"🚨 HATA: Haber mesajı işlenirken sorun oluştu: {e}\n")

async def periyodik_tarama(gorev_fonksiyonu, aralik_saniye):
    """Belirtilen görevi belirli aralıklarla çalıştırır."""
    while True:
        await gorev_fonksiyonu()
        await asyncio.sleep(aralik_saniye)

if __name__ == "__main__":
    ana_fonksiyon()