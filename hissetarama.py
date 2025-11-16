import webbrowser

def hisse_ve_telegram_botu():
    """
    Kullanıcıdan hisse kodu alır, ilgili hisse senedi sitelerini ve belirli Telegram linklerini yeni sekmelerde açar.
    """
    hisse_kodu = input("Lütfen hisse kodunu girin (örn: DOAS): \n ").upper()
    hisse_kodu2 = input("Lütfen Hisse Kodunun Detaylisini girin (örn: dogus-otomotiv): ").lower() # Detaylı kod genellikle küçük harfli olur

    # Açılacak hisse senedi web sitelerinin listesi
    hisse_siteleri = [
        f"https://www.turkishbulls.com/SignalPage.aspx?lang=en&Ticker={hisse_kodu}",
        f"https://analizim.halkyatirim.com.tr/Financial/ScoreCardDetail?hisseKod={hisse_kodu}",
        f"https://fintables.com/sirketler/{hisse_kodu}",
        f"https://www.isyatirim.com.tr/tr-tr/analiz/hisse/Sayfalar/sirket-karti.aspx?hisse={hisse_kodu}",
        "https://temettuhisseleri.com/",
        f"https://tr.tradingview.com/chart/UdPLH0fN/?symbol=BIST%3A{hisse_kodu}",
        "https://app.sentimentalgo.com/dashboard", # Bu link hisse kodu içermediği için doğrudan eklendi
        f"https://x.com/search?q={hisse_kodu}&src=typed_query",
        f"https://myfinans.net/markets?symbol={hisse_kodu}",
        f"https://bigpara.hurriyet.com.tr/borsa/hisse-fiyatlari/{hisse_kodu}-{hisse_kodu2}-detay/",
        f"https://www.borsadirekt.com//sirket-karti/{hisse_kodu}",
        "https://eksisozluk.com/borsa-istanbul--3559807", # Bu link hisse kodu içermediği için doğrudan eklendi
        f"https://uzmanpara.milliyet.com.tr/borsa/hisse-senetleri/{hisse_kodu2}-{hisse_kodu.lower()}/",
        f"https://www.foreks.com/borsa/",
        f"https://tr.investing.com/equities/{hisse_kodu2}"
        f"https://www.alnusyatirim.com/arastirma/gunluk-bist-bulteni",
        f"https://a1capital.com.tr/gunluk-teknik-bulten/",
        f"https://www.osmanlimenkul.com.tr/finansal-planlama/egitim/bulten-talep",
        f"https://www.oyakyatirim.com.tr/arastirma-raporlari",
        f"https://www.garantibbvayatirim.com.tr/arastirma-raporlari/g%C3%BCnl%C3%BCk-b%C3%BCltenler",
    ]

    # Açılacak Telegram linklerinin listesi
    telegram_linkleri = [
        "https://web.telegram.org/a/#-4643766046",
        "https://web.telegram.org/a/#7704383636",
        "https://web.telegram.org/a/#-1002635200698",
        "https://web.telegram.org/a/#-7400903857", 
        "https://web.telegram.org/a/#1622082854",
    ]

    print(f"{hisse_kodu} için ilgili hisse senedi siteleri açılıyor...")
    for url in hisse_siteleri:
        try:
            webbrowser.open_new_tab(url)
            print(f"Açılıyor: {url}")
        except Exception as e:
            print(f"Hata oluştu: {url} açılamadı. Hata: {e}")

    print("Belirtilen Telegram bağlantıları da açılıyor...")
    for url in telegram_linkleri:
        try:
            webbrowser.open_new_tab(url)
            print(f"Açılıyor: {url}")
        except Exception as e:
            print(f"Hata oluştu: {url} açılamadı. Hata: {e}")

    print("İşlem tamamlandı!")

if __name__ == "__main__":
    hisse_ve_telegram_botu()
