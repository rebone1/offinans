from telethon import TelegramClient, events
from PIL import Image
import pytesseract
import pywhatkit # WhatsApp mesajı göndermek için eklendi
import time
import re
import os

# Tesseract OCR yürütülebilir dosyasının yolunu ayarlayın.
# Kendi sisteminizdeki Tesseract kurulum yolunu buraya yazmalısınız.
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# -------------------------------
# 1. TELEGRAM BİLGİLERİ
# Kendi Telegram API ID, API Hash ve telefon numaranızı buraya girin.
api_id = 25840424
api_hash = '40402c70e16159b6573a99f9f29ff396'
phone = '+905050197665' # Hem Telegram oturumu hem de WhatsApp mesajları için kullanılacak numara
group_id = -1001408497241

# TelegramClient nesnesini oluştur
client = TelegramClient('session', api_id, api_hash)

# -------------------------------
# 2. OCR – GÖRSELİ YAZIYA ÇEVİRME
def extract_text_from_image(image_path):
    """
    Belirtilen görsel dosyasından metin çıkarmak için Tesseract OCR kullanır.
    Türkçe dil paketi kullanılır.
    """
    try:
        # PIL (Pillow) ile görseli aç ve pytesseract ile metni çıkar
        text = pytesseract.image_to_string(Image.open(image_path), lang='tur')
        print("OCR sonucu:", text)
        return text
    except Exception as e:
        print(f"OCR hatası: {e}")
        return ""

# -------------------------------
# 3. HİSSE KODUNU BULMA
# Kapsamlı BİST hisse kodları ve yaygın yazım varyasyonları listesi.
# Bu listeyi kendi ihtiyaçlarınıza göre genişletebilir veya düzenleyebilirsiniz.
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
    'ADEL', 'ALGYO', 'ALKA', 'ALKIM', 'ANELE', 'ARSAN', 'ATLAS', 'AYEN', 'AYES', 'BAKAB', 'BERA','BRISA', 'DAGI', 'DENGE','DEVA',
    'EDIP', 'EKIZ', 'ESEN', 'FADE', 'FENER', 'GARAN', 'GEDIK', 'KGYO', 'KENT', 'KONTR','LIDER', 'LINK', 'MANAS', 'MARKA','METRO',
    'ODAS', 'ORGE', 'ORMA', 'OTTO', 'PENTA', 'SELEC', 'SODSN', 'SOKE', 'SOKM', 'UFUK', 'ULAS', 'UMPAS', 'UNLU', 'USAK', 'YAYLA',
    'YİĞİT AKÜ','YİĞİTAKÜ','YIGIT AKÜ',
]

def find_hisse_adi(text):
    """
    Verilen metin içinde BİST hisse kodlarından birini arar ve bulursa döndürür.
    Metin büyük harflere dönüştürülür ve listedeki hisse kodları aranır.
    """
    text = text.upper() # Metni büyük harfe çevirerek karşılaştırmayı kolaylaştır
    for hisse in bist_hisse_kodlari:
        if hisse in text:
            print(f"Bulunan hisse: {hisse}")
            return hisse
    print("Hisse bulunamadı.")
    return None

# -------------------------------
# 4. HİSSEYİ KAYDET
def save_to_txt(hisse):
    """
    Bulunan hisse kodunu 'hisseler.txt' dosyasına ekler.
    """
    try:
        # Dosyayı ekleme ('a') modunda aç, UTF-8 kodlaması kullan
        with open("hisseler.txt", "a", encoding="utf-8") as f:
            f.write(hisse + "\n")
        print(f"'{hisse}' dosyaya kaydedildi.")
    except Exception as e:
        print(f"Dosyaya yazma hatası: {e}")

# -------------------------------
# 5. SELENIUM İLE WHATSAPP MESAJI GÖNDERME
def send_whatsapp_message(hisse_kodu):
    try:
        now = time.localtime()
        current_hour = now.tm_hour
        current_minute = now.tm_min

        # Mesajı 2 dakika sonrasına ayarla
        send_minute = current_minute + 2
        send_hour = current_hour

        if send_minute >= 60:
            send_minute -= 60
            send_hour += 1
            if send_hour >= 24:
                send_hour = 0  # Gün değişimi

        message = f"Telegram'dan gelen hisse kodu: {hisse_kodu}"
        print(f"WhatsApp mesajı gönderiliyor: '{message}' -> {phone}")

        pywhatkit.sendwhatmsg(
            phone_no=phone,
            message=message,
            time_hour=send_hour,
            time_min=send_minute,
            wait_time=20,     # Daha az bekleme süresi yeterli olur
            tab_close=False   # Tarayıcıyı kapatma
        )

        print("WhatsApp mesajı gönderme komutu verildi. Lütfen WhatsApp Web'e giriş yaptığınızdan emin olun.")
        time.sleep(5)

    except Exception as e:
        print(f"WhatsApp mesajı gönderme hatası: {e}")

# -------------------------------
# 6. TELEGRAM'DAN GÖRSEL GELİNCE İŞLEMLERİ BAŞLAT
@client.on(events.NewMessage(chats=group_id))
async def handler(event):
    """
    Belirli bir Telegram grubuna yeni bir fotoğraf geldiğinde tetiklenir.
    Fotoğrafı indirir, OCR ile metin çıkarır, hisse kodunu bulur,
    ve WhatsApp üzerinden mesaj gönderir.
    """
    if event.photo:
        print("Yeni fotoğraf bulundu. İndiriliyor...")
        # Gelen fotoğrafı geçici bir dosyaya indir
        file_path = await event.download_media()
        print(f"Fotoğraf kaydedildi: {file_path}")

        # İndirilen görselden metin çıkar
        text = extract_text_from_image(file_path)
        # Çıkarılan metinden hisse kodunu bul
        hisse = find_hisse_adi(text)

        # Eğer bir hisse kodu algılandıysa, WhatsApp mesajı gönder
        if hisse:
            save_to_txt(hisse) # Hisse kodunu dosyaya kaydet
            send_whatsapp_message(hisse) # WhatsApp mesajı gönder
        else:
            print("Görselde geçerli bir hisse kodu bulunamadı. WhatsApp mesajı gönderilmeyecek.")

        # İşlem bittikten sonra indirilen geçici görsel dosyasını sil
        if os.path.exists(file_path):
            os.remove(file_path)
            print(f"Geçici dosya silindi: {file_path}")

# -------------------------------
# 7. BAŞLAT
if __name__ == "__main__":
    print("Bot çalışıyor...")
    # Telegram client'ı başlatır ve mesajları dinlemeye başlar
    client.start(phone)
    # Botun kesinti olana kadar çalışmasını sağlar (Ctrl+C ile durdurulabilir)
    client.run_until_disconnected()
