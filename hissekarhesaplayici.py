from datetime import datetime
import requests # requests kütüphanesini HTTP istekleri göndermek için import ediyoruz

# python "C:\Users\Lenovo\Desktop\test\Python\hissekarhesaplayici.py"
# python "C:\Users\Lenovo\Desktop\test\Python\hissetarayici.py"

# telegram.ext modülünden gerekli sınıfları ve fonksiyonları import ediyoruz.
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters
from telegram import Update
import logging # Hata ayıklama için logging ekliyoruz

# Hata ayıklama için logging yapılandırması
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Telegram API bilgileri
# Lütfen bu bilgileri kendi botunuz ve kanalınız için güncelleyin!
TELEGRAM_BOT_TOKEN = '7771281478:AAEuc9EkEjJPErGAwrOudtylYR6srwYyXew' # BotFather'dan aldığınız token
TELEGRAM_CHAT_ID = '-4643766046' # Kanalınızın sohbet ID'si (genellikle negatif bir sayı)

# Kullanıcı verilerini depolamak için basit bir sözlük
# Gerçek uygulamalarda veritabanı kullanılabilir
user_data = {}

# Hesaplama fonksiyonlarınız buraya kopyalanacak (değişmeden)
def hesapla_tarih_farki(tarih_alis, tarih_satis):
    """Alış tarihinin satış tarihine olan farkını gün olarak hesaplar."""
    tarih_format = "%d-%m-%Y"
    try:
        tarih_alis_dt = datetime.strptime(tarih_alis, tarih_format)
        tarih_satis_dt = datetime.strptime(tarih_satis, tarih_format)
        return (tarih_satis_dt - tarih_alis_dt).days
    except ValueError:
        logger.error(f"Hata: Tarih formatı yanlış. Alış: {tarih_alis}, Satış: {tarih_satis}")
        return 0 # Hatalı durumda 0 gün döndür

def hesapla_maliyet_ortalamasi(alislar):
    """Tüm alımların enflasyonsuz ortalama maliyetini hesaplar."""
    if not alislar:
        return 0
    toplam_yatirim = sum(alis["adet"] * alis["fiyat"] for alis in alislar)
    toplam_adet = sum(alis["adet"] for alis in alislar)
    if toplam_adet == 0:
        return 0
    return toplam_yatirim / toplam_adet

def hesapla_enflasyona_gore_maliyet(alislar, sorgu_tarihi, ENFLASYON_ORANI):
    """Belirtilen sorgu tarihine göre alımların enflasyona göre düzeltilmiş maliyetini hesaplar."""
    if not alislar:
        return 0

    toplam_adet = sum(alis["adet"] for alis in alislar)
    if toplam_adet == 0:
        return 0

    toplam_enflasyonlu_maliyet_tutari = 0
    for alis in alislar:
        gun_farki = hesapla_tarih_farki(alis["tarih"], sorgu_tarihi)
        enflasyon_faktor = (1 + (ENFLASYON_ORANI / 365) * max(0, gun_farki)) # Negatif gün farkı olmasın
        enflasyonlu_alis_tutari = alis["adet"] * alis["fiyat"] * enflasyon_faktor
        toplam_enflasyonlu_maliyet_tutari += enflasyonlu_alis_tutari

    return toplam_enflasyonlu_maliyet_tutari / toplam_adet

def hesapla_kar_marji(hedef_fiyat, maliyet):
    """Hedef fiyat ve maliyet arasındaki kar marjını yüzde olarak hesaplar."""
    if maliyet == 0:
        return float('inf') if hedef_fiyat > 0 else 0.0 # Maliyet sıfırsa ve fiyat pozitifse sonsuz kar
    return ((hedef_fiyat - maliyet) / maliyet) * 100

def hesapla_zaman_ortalamasi(alislar, hedef_tarih_str):
    """Alımların ağırlıklı ortalama tarihinden hedef tarihe kadar geçen süreyi gün olarak hesaplar."""
    if not alislar:
        return 0

    toplam_adet = sum([alis['adet'] for alis in alislar])
    if toplam_adet == 0:
        return 0

    hedef_tarih = datetime.strptime(hedef_tarih_str, '%d-%m-%Y')
    toplam_agirlikli_gun_farki = 0

    for alis in alislar:
        try:
            alis_tarih = datetime.strptime(alis['tarih'], '%d-%m-%Y')
            gun_farki = (hedef_tarih - alis_tarih).days
            toplam_agirlikli_gun_farki += alis['adet'] * gun_farki
        except ValueError:
             pass # Hata yönetimi

    return toplam_agirlikli_gun_farki / toplam_adet

# Telegram'a mesaj gönderme fonksiyonu (bot içinde farklı kullanılabilir, logging ekledim)
def telegram_mesaj_gonder(mesaj, token, chat_id):
    """Belirtilen Telegram kanalına mesaj gönderir."""
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {
        'chat_id': chat_id,
        'text': mesaj
    }
    try:
        response = requests.post(url, data=payload)
        response.raise_for_status()
        logger.info(f"Telegram'a mesaj başarıyla gönderildi! Chat ID: {chat_id}")
    except requests.exceptions.RequestException as e:
        logger.error(f"Telegram'a mesaj gönderilirken hata oluştu: {e}")

# --- Bot Komutları ve İşleyiciler ---

async def start(update: Update, context):
    """Bot başlatıldığında gönderilen mesaj."""
    user_data[update.effective_chat.id] = {} # Kullanıcı verilerini sıfırla
    await update.message.reply_text(
        "Merhaba! Hisse Kar/Zarar ve Karşılaştırma Hesaplayıcıya hoş geldiniz.\n"
        "Hesaplamaya başlamak için /hesapla komutunu kullanın."
    )

async def hesapla_baslat(update: Update, context):
    """Hesaplama sürecini başlatan komut."""
    chat_id = update.effective_chat.id
    user_data[chat_id] = {'step': 'hisse_adi', 'alislar': []}
    await update.message.reply_text("Hesaplama yapmak istediğiniz hissenin adı nedir? (Örn: THYAO)")

async def process_message(update: Update, context):
    """Kullanıcının gönderdiği metin mesajlarını işler."""
    chat_id = update.effective_chat.id
    current_step = user_data.get(chat_id, {}).get('step')
    message_text = update.message.text.strip()

    if current_step == 'hisse_adi':
        user_data[chat_id]['HİSSE_ADI'] = message_text.upper()
        user_data[chat_id]['step'] = 'kac_kademe'
        await update.message.reply_text("Kaç farklı tarihte alım yaptınız? (Sayı girin, örn: 3)")

    elif current_step == 'kac_kademe':
        try:
            kac_kademe = int(message_text)
            if kac_kademe <= 0:
                await update.message.reply_text("Lütfen pozitif bir sayı girin.")
                return
            user_data[chat_id]['kac_kademe'] = kac_kademe
            user_data[chat_id]['current_kademe'] = 0
            user_data[chat_id]['step'] = 'alis_tarih'
            await update.message.reply_text(f"{user_data[chat_id]['current_kademe'] + 1}. alımın tarihi (GG-AA-YYYY):")
        except ValueError:
            await update.message.reply_text("Hatalı giriş. Lütfen bir tam sayı girin.")

    elif current_step == 'alis_tarih':
        try:
            datetime.strptime(message_text, "%d-%m-%Y")
            user_data[chat_id]['alis_tarih'] = message_text
            user_data[chat_id]['step'] = 'alis_adet'
            await update.message.reply_text("Alımın adedi (örn: 100):")
        except ValueError:
            await update.message.reply_text("Hatalı tarih formatı. Lütfen GG-AA-YYYY formatında girin.")

    elif current_step == 'alis_adet':
        try:
            adet = int(message_text)
            if adet <= 0:
                await update.message.reply_text("Adet 0'dan büyük olmalıdır.")
                return
            user_data[chat_id]['alis_adet'] = adet
            user_data[chat_id]['step'] = 'alis_fiyat'
            await update.message.reply_text("Alımın fiyatı (TL, örn: 204.90):")
        except ValueError:
            await update.message.reply_text("Hatalı giriş. Lütfen bir tam sayı girin.")

    elif current_step == 'alis_fiyat':
        try:
            fiyat = float(message_text.replace(',', '.')) # Virgüllü sayıyı noktaya çevir
            if fiyat < 0:
                await update.message.reply_text("Fiyat negatif olamaz.")
                return
            user_data[chat_id]['alislar'].append({
                'tarih': user_data[chat_id]['alis_tarih'],
                'adet': user_data[chat_id]['alis_adet'],
                'fiyat': fiyat
            })
            user_data[chat_id]['current_kademe'] += 1

            if user_data[chat_id]['current_kademe'] < user_data[chat_id]['kac_kademe']:
                user_data[chat_id]['step'] = 'alis_tarih'
                await update.message.reply_text(f"{user_data[chat_id]['current_kademe'] + 1}. alımın tarihi (GG-AA-YYYY):")
            else:
                user_data[chat_id]['step'] = 'enflasyon_orani'
                await update.message.reply_text("Yıllık Enflasyon Oranı Yüzde Kaç? (Sadece sayıyı girin, örn: 4 için 4):")
        except ValueError:
            await update.message.reply_text("Hatalı giriş. Lütfen geçerli bir sayı girin.")

    elif current_step == 'enflasyon_orani':
        try:
            enflasyon_yuzde = float(message_text.replace(',', '.'))
            if enflasyon_yuzde < 0:
                await update.message.reply_text("Enflasyon oranı negatif olamaz.")
                return
            user_data[chat_id]['ENFLASYON_ORANI'] = enflasyon_yuzde / 100.0
            user_data[chat_id]['step'] = 'hedef_fiyat'
            await update.message.reply_text("Hisse için hedef satış fiyatınız kaç TL?")
        except ValueError:
            await update.message.reply_text("Hatalı giriş. Lütfen geçerli bir sayı girin.")

    elif current_step == 'hedef_fiyat':
        try:
            hedef_fiyat = float(message_text.replace(',', '.'))
            if hedef_fiyat < 0:
                await update.message.reply_text("Hedef fiyat negatif olamaz.")
                return
            user_data[chat_id]['HEDEF_FIYAT'] = hedef_fiyat
            user_data[chat_id]['step'] = 'bist_ilk'
            await update.message.reply_text("BIST 100 (Dönem Başı Değer):")
        except ValueError:
            await update.message.reply_text("Hatalı giriş. Lütfen geçerli bir sayı girin.")

    elif current_step == 'bist_ilk':
        try:
            user_data[chat_id]['BISTOO_ilk'] = float(message_text.replace(',', '.'))
            user_data[chat_id]['step'] = 'bist_son'
            await update.message.reply_text("BIST 100 (Dönem Sonu Değer):")
        except ValueError:
            await update.message.reply_text("Hatalı giriş. Lütfen geçerli bir sayı girin.")

    elif current_step == 'bist_son':
        try:
            bist_son = float(message_text.replace(',', '.'))
            bist_ilk = user_data[chat_id]['BISTOO_ilk']
            if bist_ilk == 0:
                await update.message.reply_text("BIST 100 dönem başı değeri sıfır olamaz. Tekrar girin.")
                user_data[chat_id]['step'] = 'bist_ilk'
                return
            user_data[chat_id]['BISTOO'] = ((bist_son - bist_ilk) / bist_ilk) * 100
            user_data[chat_id]['step'] = 'altin_ilk'
            await update.message.reply_text("ALTIN (Gram TL) (Dönem Başı Değer):")
        except ValueError:
            await update.message.reply_text("Hatalı giriş. Lütfen geçerli bir sayı girin.")

    elif current_step == 'altin_ilk':
        try:
            user_data[chat_id]['ALTIN_ilk'] = float(message_text.replace(',', '.'))
            user_data[chat_id]['step'] = 'altin_son'
            await update.message.reply_text("ALTIN (Gram TL) (Dönem Sonu Değer):")
        except ValueError:
            await update.message.reply_text("Hatalı giriş. Lütfen geçerli bir sayı girin.")

    elif current_step == 'altin_son':
        try:
            altin_son = float(message_text.replace(',', '.'))
            altin_ilk = user_data[chat_id]['ALTIN_ilk']
            if altin_ilk == 0:
                await update.message.reply_text("ALTIN dönem başı değeri sıfır olamaz. Tekrar girin.")
                user_data[chat_id]['step'] = 'altin_ilk'
                return
            user_data[chat_id]['ALTIN'] = ((altin_son - altin_ilk) / altin_ilk) * 100
            user_data[chat_id]['step'] = 'dolar_ilk'
            await update.message.reply_text("DOLAR/TL (Dönem Başı Değer):")
        except ValueError:
            await update.message.reply_text("Hatalı giriş. Lütfen geçerli bir sayı girin.")

    elif current_step == 'dolar_ilk':
        try:
            user_data[chat_id]['DOLAR_ilk'] = float(message_text.replace(',', '.'))
            user_data[chat_id]['step'] = 'dolar_son'
            await update.message.reply_text("DOLAR/TL (Dönem Sonu Değer):")
        except ValueError:
            await update.message.reply_text("Hatalı giriş. Lütfen geçerli bir sayı girin.")

    elif current_step == 'dolar_son':
        try:
            dolar_son = float(message_text.replace(',', '.'))
            dolar_ilk = user_data[chat_id]['DOLAR_ilk']
            if dolar_ilk == 0:
                await update.message.reply_text("DOLAR dönem başı değeri sıfır olamaz. Tekrar girin.")
                user_data[chat_id]['step'] = 'dolar_ilk'
                return
            user_data[chat_id]['DOLAR'] = ((dolar_son - dolar_ilk) / dolar_ilk) * 100
            user_data[chat_id]['step'] = 'bitcoin_ilk'
            await update.message.reply_text("BITCOIN (USD) (Dönem Başı Değer):")
        except ValueError:
            await update.message.reply_text("Hatalı giriş. Lütfen geçerli bir sayı girin.")

    elif current_step == 'bitcoin_ilk':
        try:
            user_data[chat_id]['BITCOIN_ilk'] = float(message_text.replace(',', '.'))
            user_data[chat_id]['step'] = 'bitcoin_son'
            await update.message.reply_text("BITCOIN (USD) (Dönem Sonu Değer):")
        except ValueError:
            await update.message.reply_text("Hatalı giriş. Lütfen geçerli bir sayı girin.")

    elif current_step == 'bitcoin_son':
        try:
            bitcoin_son = float(message_text.replace(',', '.'))
            bitcoin_ilk = user_data[chat_id]['BITCOIN_ilk']
            if bitcoin_ilk == 0:
                await update.message.reply_text("BITCOIN dönem başı değeri sıfır olamaz. Tekrar girin.")
                user_data[chat_id]['step'] = 'bitcoin_ilk'
                return
            user_data[chat_id]['BITCOIN'] = ((bitcoin_son - bitcoin_ilk) / bitcoin_ilk) * 100
            # Tüm veriler toplandı, hesaplamaları yap ve sonucu gönder
            await hesaplamalari_yap_ve_gonder(update, context) # async olduğu için await ekliyoruz
            user_data[chat_id] = {} # İşlem bitince verileri temizle
        except ValueError:
            await update.message.reply_text("Hatalı giriş. Lütfen geçerli bir sayı girin.")

    else:
        await update.message.reply_text("Anlamadım. Lütfen /hesapla yazarak başlayın.")


async def hesaplamalari_yap_ve_gonder(update: Update, context):
    """Tüm veriler toplandıktan sonra hesaplamaları yapar ve çıktıyı Telegram'a gönderir."""
    chat_id = update.effective_chat.id
    data = user_data[chat_id]

    alislar = data['alislar']
    ENFLASYON_ORANI = data['ENFLASYON_ORANI']
    HEDEF_FIYAT = data['HEDEF_FIYAT']
    HİSSE_ADI = data['HİSSE_ADI']
    BISTOO = data['BISTOO']
    ALTIN = data['ALTIN']
    DOLAR = data['DOLAR']
    BITCOIN = data['BITCOIN']

    su_an_tarihi = datetime.now().strftime("%d-%m-%Y")

    maliyet_enflasyonsuz = hesapla_maliyet_ortalamasi(alislar)
    maliyet_enflasyonlu = hesapla_enflasyona_gore_maliyet(alislar, su_an_tarihi, ENFLASYON_ORANI)
    zaman_ortalamasi_gun = hesapla_zaman_ortalamasi(alislar, su_an_tarihi)

    kar_marj_enflasyonsuz = hesapla_kar_marji(HEDEF_FIYAT, maliyet_enflasyonsuz)
    kar_marj_enflasyonlu = hesapla_kar_marji(HEDEF_FIYAT, maliyet_enflasyonlu)

    toplam_adet = sum([alis['adet'] for alis in alislar])
    toplam_enflasyonsuz_maliyet_tutari = maliyet_enflasyonsuz * toplam_adet
    toplam_enflasyonlu_maliyet_tutari = maliyet_enflasyonlu * toplam_adet
    hedef_fiyat_toplam_deger = HEDEF_FIYAT * toplam_adet
    kazanc_kayip_enflasyonsuz = hedef_fiyat_toplam_deger - toplam_enflasyonsuz_maliyet_tutari
    kazanc_kayip_enflasyonlu = hedef_fiyat_toplam_deger - toplam_enflasyonlu_maliyet_tutari

    # Çıktıyı string olarak hazırlama
    output_message = []
    output_message.append("═"*40)
    output_message.append(f"          HESAPLAMA SONUÇLARI ({HİSSE_ADI})")
    output_message.append("═"*40)
    output_message.append(f"\nHesaplama Tarihi        : {su_an_tarihi}")
    output_message.append(f"Hisse Adı               : {HİSSE_ADI}")
    output_message.append(f"İlk Alım Tarihi         : {alislar[0]['tarih']}")
    output_message.append(f"Son Alım Tarihi         : {alislar[-1]['tarih']}")
    output_message.append(f"İlk Alımdan Bugüne Süre : {hesapla_tarih_farki(alislar[0]['tarih'], su_an_tarihi)} Gün")
    output_message.append(f"Ağırlıklı Ortalama Alım Tarihinden Bugüne Süre: {zaman_ortalamasi_gun:.2f} Gün")
    output_message.append(f"Toplam Lot/Adet         : {toplam_adet}")
    output_message.append(f"Enflasyonsuz Maliyet Ort.: {maliyet_enflasyonsuz:.2f} TL")
    output_message.append(f"Yıllık Enflasyon Oranı  : %{ENFLASYON_ORANI * 100:.2f}")
    output_message.append(f"Enflasyonlu Maliyet Ort. (Bugün İçin): {maliyet_enflasyonlu:.2f} TL")
    output_message.append(f"Hedef Satış Fiyatı      : {HEDEF_FIYAT:.2f} TL")

    output_message.append("\n▬▬▬ Hedef Fiyat İçin Kar/Zarar Analizi ▬▬▬")
    output_message.append(f"Enflasyonsuz Kar Marjı : %{kar_marj_enflasyonsuz:.2f}")
    output_message.append(f"Enflasyonlu Kar Marjı  : %{kar_marj_enflasyonlu:.2f}")

    output_message.append(f"Toplam Enflasyonsuz Maliyet: {toplam_enflasyonsuz_maliyet_tutari:.2f} TL")
    output_message.append(f"Toplam Enflasyonlu Maliyet : {toplam_enflasyonlu_maliyet_tutari:.2f} TL")
    output_message.append(f"Hedef Fiyat Üzerinden Toplam Değer: {hedef_fiyat_toplam_deger:.2f} TL")
    output_message.append(f"Hedef Fiyat Üzerinden Kazanılan/Kaybedilen (Enflasyonsuz): {kazanc_kayip_enflasyonsuz:.2f} TL")
    output_message.append(f"Hedef Fiyat Üzerinden Kazanılan/Kaybedilen (Enflasyonlu)  : {kazanc_kayip_enflasyonlu:.2f} TL")

    output_message.append("\n▬▬▬ Piyasa Karşılaştırmaları (Enflasyonsuz Kar Marjına Göre) ▬▬▬")

    output_message.append(f"\nBIST 100 Bu Dönemde Değişim : %{BISTOO:.2f}")
    output_message.append(f"BIST 100'e Göre Fark        : %{kar_marj_enflasyonsuz - BISTOO:.2f}")

    output_message.append(f"\nALTIN Bu Dönemde Değişim    : %{ALTIN:.2f}")
    output_message.append(f"ALTIN'a Göre Fark           : %{kar_marj_enflasyonsuz - ALTIN:.2f}")

    output_message.append(f"\nDOLAR Bu Dönemde Değişim    : %{DOLAR:.2f}")
    output_message.append(f"DOLAR'a Göre Fark           : %{kar_marj_enflasyonsuz - DOLAR:.2f}")

    output_message.append(f"\nBİTCOİN Bu Dönemde Değişim  : %{BITCOIN:.2f}")
    output_message.append(f"BİTCOİN'e Göre Fark         : %{kar_marj_enflasyonsuz - BITCOIN:.2f}")

    output_message.append("\n" + "═"*40)
    output_message.append("          HESAPLAMA SONU BİTTİ")
    output_message.append("═"*40)

    final_message = "\n".join(output_message)

    # Mesajı parçalara böl (Telegram 4096 karakter sınırı)
    if len(final_message) > 4000:
        # Mesajı parçalara böl
        parts = []
        lines = final_message.split('\n')
        current_part = ""
        
        for line in lines:
            if len(current_part + line + "\n") > 4000:
                parts.append(current_part)
                current_part = line + "\n"
            else:
                current_part += line + "\n"
        
        if current_part:
            parts.append(current_part)
        
        # Her parçayı ayrı mesaj olarak gönder
        for i, part in enumerate(parts):
            if i == 0:
                await update.message.reply_text(f"```\n{part}\n```", parse_mode='MarkdownV2')
            else:
                await update.message.reply_text(f"```\n{part}\n```", parse_mode='MarkdownV2')
    else:
        # Tek mesaj olarak gönder
        await update.message.reply_text(f"```\n{final_message}\n```", parse_mode='MarkdownV2')


def main():
    """Botu başlatır."""
    try:
        # Basit Application oluşturma
        application = ApplicationBuilder().token(TELEGRAM_BOT_TOKEN).build()

        # İşleyicileri application'a ekliyoruz
        application.add_handler(CommandHandler("start", start))
        application.add_handler(CommandHandler("hesapla", hesapla_baslat))
        application.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), process_message))

        # Botu çalıştırmaya başla
        logger.info("Bot çalışıyor...")
        application.run_polling(allowed_updates=Update.ALL_TYPES)
        
    except Exception as e:
        logger.error(f"Bot başlatılırken hata oluştu: {e}")
        print(f"Hata: {e}")

if __name__ == '__main__':
    main()