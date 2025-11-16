import math
import datetime
import webbrowser # Bu kütüphane, botunuzun çalıştığı sunucuda gerçek bir tarayıcı açmaz, ancak kodu yerel olarak test ederken işe yarar.
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# python "C:\Users\Lenovo\Desktop\test\Python\halkarzbot2.py"

# --- BOT AYARLARI ---
# Telegram Botunuzun Tokeni. BotFather'dan aldığınız tokenı buraya yapıştırın.
BOT_TOKEN = "7897330428:AAEURpmLLm2IbkQWZm32YW7GzQar-KtfWao"
# Botunuzun mesaj göndereceği grubun veya sohbetin ID'si. Genellikle negatif bir sayıdır.
# Eğer bot sadece komutlara cevap verecekse bu satıra gerek kalmaz.
TELEGRAM_CHAT_ID = '-4643766046'

# --- YARDIMCI FONKSİYONLAR ---
# Orijinal halka arz analiz fonksiyonunuzun basitleştirilmiş ve bot uyumlu hali.
# Bot üzerinden detaylı adım adım bilgi alma yerine, komut argümanlarıyla temel bilgileri alır.
async def halka_arz_analiz_bot_versiyonu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    args = context.args # Kullanıcının komutla birlikte gönderdiği argümanları alırız.

    # Kullanım formatı kontrolü
    if len(args) != 4:
        await update.message.reply_text(
            "Hatalı kullanım! Lütfen komutu şu formatta girin:\n"
            "`/analiz <HalkaArzFiyati> <ToplamHesapSayisi> <KrediKartiKullanildiMi (E/H)> <AnlikHisseFiyati>`\n\n"
            "Örnek:\n"
            "`/analiz 25.50 2 E 100.00`"
        )
        return

    try:
        # Argümanları al ve uygun tiplere dönüştür
        halka_arz_fiyati = float(args[0])
        toplam_hesap_sayisi = int(args[1])
        kredi_karti_kullanildi_mi_str = args[2].lower() # 'e' veya 'h'
        anlik_fiyat = float(args[3])

        # Temel doğrulamalar
        if halka_arz_fiyati <= 0 or anlik_fiyat < 0 or toplam_hesap_sayisi <= 0:
            await update.message.reply_text("Halka arz fiyatı, anlık fiyat ve hesap sayısı pozitif olmalıdır.")
            return

        # Kredi kartı kullanım durumunu ayarla
        kredi_karti_kullanildi_mi = "Evet" if kredi_karti_kullanildi_mi_str == 'e' else "Hayır"
        if kredi_karti_kullanildi_mi_str not in ['e', 'h']:
            await update.message.reply_text("Kredi Kartı Kullanıldı mı? için 'E' veya 'H' girilmelidir.")
            return

        # --- Analiz Mantığı Başlangıcı (Orijinal kodunuzdan uyarlanmıştır) ---
        # Basitlik için bazı varsayılan değerler
        halka_arz_adi = "Bot Analizi"
        halka_arz_tarihi_str = "Belirtilmedi"
        satis_liste_tarihi_str = "Belirtilmedi"
        iade_yapildi = "Hayır" # Bu kısım için ayrı bir komut/sorgu eklenebilir
        alis_menusu = "Belirtilmedi"
        maliyet = halka_arz_fiyati

        # Lot sayısı basitleştirildi: Her hesap için 1 lot varsayımı veya toplam hesap sayısı kadar lot
        # Daha doğru bir analiz için, lot sayısını da parametre olarak almanız gerekebilir.
        total_allocated_lots = toplam_hesap_sayisi # Basitçe toplam hesap sayısı kadar lot olduğunu varsayalım

        # Gider Hesaplamaları
        cc_fee = 0.0
        kredi_karti_tutari = 0.0
        if kredi_karti_kullanildi_mi == "Evet":
            # Kredi kartı çekim tutarını tahmin edelim veya bu da bir parametre olabilir
            kredi_karti_tutari = halka_arz_fiyati * total_allocated_lots # Tahmini çekim tutarı
            cc_fee = kredi_karti_tutari * 0.039 # %3.9 komisyon

        eft_fee = (toplam_hesap_sayisi - 1) * 6.40 if toplam_hesap_sayisi > 0 else 0.0
        # Eğer iade yapıldıysa EFT ücretini ikiye katla (tek yönlü hesaplanmıştı)
        if iade_yapildi == "Evet":
            eft_fee *= 2

        # Toplam borsa komisyonu (alış + satış)
        # Bu kısımda, lotların anlık fiyattan satıldığı varsayılır.
        total_commission = (maliyet * total_allocated_lots * 0.002) + \
                           (anlik_fiyat * total_allocated_lots * 0.002)

        total_cc_eft_fees = cc_fee + eft_fee
        total_expenses = total_cc_eft_fees + total_commission

        total_cost = total_allocated_lots * maliyet

        # Brüt Kar/Zarar
        total_realized_brut_profit = (anlik_fiyat - maliyet) * total_allocated_lots

        # Net Kar/Zarar (Giderler düşüldükten sonra)
        total_realized_net_profit = total_realized_brut_profit - total_expenses

        # Yüzdesel Net Kar/Zarar
        net_profit_percentage = (total_realized_net_profit / total_cost) * 100 if total_cost > 0 else 0.0

        # --- Çıktı Mesajını Oluşturma ---
        output_message = f"### Halka Arz Analiz Sonuçları: {halka_arz_adi} ###\n\n"
        output_message += f"**Halka Arz Fiyatı:** {maliyet:.2f} TL\n"
        output_message += f"**Toplam Hesap Sayısı:** {toplam_hesap_sayisi}\n"
        output_message += f"**Toplam Tahsis Edilen Lot (Tahmini):** {total_allocated_lots}\n"
        output_message += f"**Kredi Kartı Kullanımı:** {kredi_karti_kullanildi_mi}\n"
        if kredi_karti_kullanildi_mi == "Evet":
            output_message += f"**Kredi Kartı Çekim Tutarı (Tahmini):** {kredi_karti_tutari:.2f} TL\n"
        output_message += f"**Anlık Hisse Fiyatı:** {anlik_fiyat:.2f} TL\n\n"

        output_message += "--- **Giderler** ---\n"
        output_message += f"Kredi Kartı Komisyon Gideri: {cc_fee:.2f} TL\n"
        output_message += f"EFT/Transfer Gideri: {eft_fee:.2f} TL\n"
        output_message += f"Toplam Borsa Komisyonu (Alış+Satış): {total_commission:.2f} TL\n"
        output_message += f"**TOPLAM GİDERLER:** {total_expenses:.2f} TL\n\n"

        output_message += "--- **Sonuçlar** ---\n"
        output_message += f"**Toplam Maliyet:** {total_cost:.2f} TL\n"
        output_message += f"Toplam Brüt Kar/Zarar: "
        output_message += f"+{total_realized_brut_profit:.2f} TL\n" if total_realized_brut_profit >= 0 else f"{total_realized_brut_profit:.2f} TL\n"

        output_message += f"**TOPLAM NET KAR/ZARAR:** "
        output_message += f"+{total_realized_net_profit:.2f} TL\n" if total_realized_net_profit >= 0 else f"{total_realized_net_profit:.2f} TL\n"

        output_message += f"**TOPLAM YÜZDESEL NET KAR/ZARAR:** "
        output_message += f"+%{net_profit_percentage:.2f}\n\n" if net_profit_percentage >= 0 else f"%{net_profit_percentage:.2f}\n\n"

        # 10 Tavan Projeksiyonu
        if maliyet > 0 and total_allocated_lots > 0:
            output_message += "### **10-Tavan Projeksiyonu** ###\n"
            current_price_tavan = maliyet
            for i in range(1, 11):
                current_price_tavan *= 1.10
                potential_brut_profit_at_tavan = (current_price_tavan - maliyet) * total_allocated_lots
                potential_buy_commission = maliyet * total_allocated_lots * 0.002
                potential_sell_commission = current_price_tavan * total_allocated_lots * 0.002
                potential_total_commission = potential_buy_commission + potential_sell_commission
                potential_net_profit_at_tavan = potential_brut_profit_at_tavan - total_cc_eft_fees - potential_total_commission
                output_message += f"*{i}. Tavan Fiyat:* {current_price_tavan:.2f} TL | "
                output_message += f"NET KAR: +{potential_net_profit_at_tavan:.2f} TL\n" if potential_net_profit_at_tavan >= 0 else f"NET ZARAR: {potential_net_profit_at_tavan:.2f} TL\n"
            output_message += "\n"

            # 10 Taban Projeksiyonu
            output_message += "### **10-Taban Projeksiyonu** ###\n"
            current_price_taban = maliyet
            for i in range(1, 11):
                current_price_taban *= 0.90
                current_price_taban_floored = max(0, current_price_taban) # Fiyat 0'ın altına düşemez
                potential_brut_profit_at_taban = (current_price_taban_floored - maliyet) * total_allocated_lots
                potential_buy_commission = maliyet * total_allocated_lots * 0.002
                potential_sell_commission = current_price_taban_floored * total_allocated_lots * 0.002
                potential_total_commission = potential_buy_commission + potential_sell_commission
                potential_net_profit_at_taban = potential_brut_profit_at_taban - total_cc_eft_fees - potential_total_commission
                output_message += f"*{i}. Taban Fiyat:* {current_price_taban_floored:.2f} TL | "
                output_message += f"NET KAR: +{potential_net_profit_at_taban:.2f} TL\n" if potential_net_profit_at_taban >= 0 else f"NET ZARAR: {potential_net_profit_at_taban:.2f} TL\n"
            output_message += "\n"

        else:
            output_message += "10 Tavan/Taban projeksiyonu için halka arz fiyatı ve toplam lot pozitif olmalıdır.\n\n"

        # Son mesajı gönder
        await update.message.reply_text(output_message, parse_mode='Markdown') # Markdown ile kalın/italik yazma
        await update.message.reply_text("Analiz tamamlandı. İyi günler!")

    except ValueError:
        await update.message.reply_text(
            "Geçersiz sayısal giriş. Lütfen fiyat ve hesap sayısı için geçerli sayılar girin."
        )
    except Exception as e:
        await update.message.reply_text(f"Bir hata oluştu: `{e}`") # Hata mesajını kod bloğunda göster

# --- TELEGRAM BOT KOMUT İŞLEYİCİLERİ ---
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Bot başlatıldığında veya /start komutu gönderildiğinde hoş geldin mesajı gönderir."""
    welcome_message = (
        "Merhaba! Halka Arz Analiz Botu'na hoş geldiniz.\n\n"
        "Şu an için hızlı analiz yapmak için `/analiz` komutunu kullanabilirsiniz.\n"
        "**Kullanım:** `/analiz <HalkaArzFiyati> <ToplamHesapSayisi> <KrediKartiKullanildiMi (E/H)> <AnlikHisseFiyati>`\n\n"
        "**Örnek:** `/analiz 25.50 2 E 100.00`\n\n"
        "**Not:** Bu komut, detaylı hesap bazında lot, satış durumu veya iade gibi bilgileri tek tek sormaz. Tam analiz için orijinal Python scriptini doğrudan kullanmanız daha uygun olabilir.\n\n"
        "Ayrıca, bazı web sitelerine hızlı erişim için:\n"
        "• `/halkarzcom` - halkarz.com'u açar\n"
        "• `/lothesaplama` - hesaptablosu.net/halka-arz-lot-hesaplama adresini açar\n\n"
        "Lütfen botu bir grupta kullanıyorsanız, botun mesajları okuma ve gönderme yetkisi olduğundan emin olun."
    )
    await update.message.reply_text(welcome_message, parse_mode='Markdown')

async def halkarzcom_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Halkarz.com web sitesinin bağlantısını gönderir."""
    url = "https://halkarz.com/"
    await update.message.reply_text(f"Halk Arz ana sayfası: {url}")

async def lothesaplama_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Lot hesaplama web sitesinin bağlantısını gönderir."""
    url = "https://hesaptablosu.net/halka-arz-lot-hesaplama/"
    await update.message.reply_text(f"Lot hesaplama sayfası: {url}")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Komut olmayan mesajlara cevap verir."""
    await update.message.reply_text(
        "Üzgünüm, sadece komutları anlıyorum. "
        "Lütfen `/start` yazarak komutları ve nasıl kullanacağınızı öğrenin."
    )

async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Hataları loglar ve kullanıcıya dostça bir hata mesajı gönderir."""
    print(f"Hata oluştu: {context.error} for update {update}")
    if update.effective_message:
        await update.effective_message.reply_text("Üzgünüm, bir hata oluştu. Lütfen daha sonra tekrar deneyin veya komutunuzu kontrol edin.")

# --- ANA PROGRAM ---
def main():
    """Botu başlatır ve komutları dinlemeye başlar."""
    # Application nesnesini oluştur ve bot tokenini ver.
    application = Application.builder().token(BOT_TOKEN).build()

    # Komut işleyicilerini (handlers) ekle
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("halkarzcom", halkarzcom_command))
    application.add_handler(CommandHandler("lothesaplama", lothesaplama_command))
    application.add_handler(CommandHandler("analiz", halka_arz_analiz_bot_versiyonu)) # Analiz komutu

    # Komut olmayan metin mesajları için işleyici
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    # Hata işleyiciyi ekle
    application.add_error_handler(error_handler)

    print("Telegram Botu başlatılıyor...")
    # Botu başlat ve sonsuz döngüde çalıştır (Ctrl+C ile durdurulur)
    application.run_polling(allowed_updates=Update.ALL_TYPES)
    print("Telegram Botu durduruldu.")

if __name__ == "__main__":
    main()