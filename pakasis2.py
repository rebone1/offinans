import json
import os
import datetime
import matplotlib.pyplot as plt
from time import sleep
from telethon import TelegramClient
import asyncio

# --- Telegram API bilgileri ---
api_id = 25840424
api_hash = '40402c70e16159b6573a99f9f29ff396'
telefon_numarasi = '+905050197665'
hedef_grup_id = -1002882905041  # Telegram grup ID

client = TelegramClient('bahis_oturum', api_id, api_hash)

async def telegram_bildirim_async(mesaj):
    try:
        await client.start(phone=telefon_numarasi)
        await client.send_message(hedef_grup_id, mesaj)
    except Exception as e:
        print(f"Telegram bildirimi gönderilemedi: {e}")

def telegram_bildirim(mesaj):
    asyncio.run(telegram_bildirim_async(mesaj))

SAVE_FILE = "bahis_oyunlar.json"
LOG_FILE = "bahis_rapor.txt"

def kaydet_tum_oyunlar(data):
    with open(SAVE_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

def yukle_tum_oyunlar():
    if os.path.exists(SAVE_FILE):
        with open(SAVE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def rapor_yaz(data):
    tarih = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"{tarih} | Basamak: {data['basamak']-1} | Kazanç: {data['toplam_kazanc']:.2f} TL | Kasa: {data['kasada_kalan']:.2f} TL\n")

def input_float(prompt, min_value=None, max_value=None):
    while True:
        try:
            val = float(input(prompt))
            if (min_value is not None and val < min_value) or (max_value is not None and val > max_value):
                print(f"Lütfen {min_value} ile {max_value} arasında bir değer giriniz.")
                continue
            return val
        except ValueError:
            print("Geçerli bir sayı giriniz.")

def input_yes_no(prompt):
    while True:
        val = input(prompt).strip().lower()
        if val in ['evet', 'e', 'yes', 'y']:
            return True
        elif val in ['hayır', 'h', 'no', 'n']:
            return False
        else:
            print("Lütfen 'evet' ya da 'hayır' şeklinde cevap verin.")

def risk_ayar():
    print("Risk seviyenizi seçin:\n1- Düşük (Bahis artışı %5)\n2- Orta (Bahis artışı %12.5)\n3- Yüksek (Bahis artışı %25)")
    while True:
        secim = input("Seçiminiz (1/2/3): ")
        if secim == '1':
            return 1.05
        elif secim == '2':
            return 1.125
        elif secim == '3':
            return 1.25
        else:
            print("Lütfen 1, 2 veya 3 seçin.")

def bahis_sistemi(onceki_oyun=None):
    print("📊 Gelişmiş 1/4 Kasa Bahis Yönetim Sistemi\n")

    if onceki_oyun:
        print("Kayıtlı oyun yüklendi, devam ediliyor...\n")
        toplam_kasa = onceki_oyun['baslangic_kasa']
        hedef_kasa = onceki_oyun['hedef_kasa']
        risk_artis = onceki_oyun['risk_artis']
        bahis_miktari = onceki_oyun['bahis_miktari']
        kasada_kalan = onceki_oyun['kasada_kalan']
        toplam_kazanc = onceki_oyun['toplam_kazanc']
        basamak = onceki_oyun['basamak']
        kasalar = onceki_oyun['kasalar']
        bahisler = onceki_oyun['bahisler']
        baslangic_tarihi = onceki_oyun['baslangic_tarihi']
    else:
        toplam_kasa = input_float("Başlangıç toplam kasan (TL): ", min_value=1)
        baslangic_tarihi = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        hedef_girdi = input("Hedef kasanı TL olarak mı yoksa yüzde olarak mı belirlemek istersin? (TL/%) : ").strip().lower()
        if hedef_girdi == 'tl':
            hedef_kasa = input_float("Hedef kasanı yaz (TL): ", min_value=toplam_kasa)
        elif hedef_girdi == '%':
            yuzde = input_float("Kar hedefi yüzde olarak gir (örn: 20): ", min_value=1)
            hedef_kasa = toplam_kasa * (1 + yuzde / 100)
            print(f"Hedef kasa otomatik olarak {hedef_kasa:.2f} TL olarak ayarlandı.")
        else:
            hedef_kasa = input_float("Hedef kasanı yaz (TL): ", min_value=toplam_kasa)
        risk_artis = risk_ayar()
        bahis_miktari = toplam_kasa / 4
        kasada_kalan = toplam_kasa
        toplam_kazanc = 0
        basamak = 1
        kasalar = [kasada_kalan]
        bahisler = []

    oyun_bitti = False

    while not oyun_bitti:
        print(f"\n--- Basamak {basamak} ---")
        print(f"Bahis miktarı: {bahis_miktari:.2f} TL")
        oran = input_float(f"{basamak}. basamağın oranını gir (örn: 1.50): ", min_value=1.01)
        print(f"Kasada kalan: {kasada_kalan:.2f} TL")

        kazanildi_mi = input_yes_no("Bu basamakta kazandın mı? (evet/hayır): ")

        if kazanildi_mi:
            kazanc = bahis_miktari * oran
            toplam_kazanc += kazanc
            kasada_kalan += kazanc - bahis_miktari
            print(f"Bu basamakta kazandın! Kazanç: {kazanc:.2f} TL")
        else:
            kasada_kalan -= bahis_miktari
            print("Kaybettin bu basamakta.")

        kasalar.append(kasada_kalan)
        bahisler.append(bahis_miktari)

        if kasada_kalan <= 0:
            print("Kasanda yeterli bakiye kalmadı. Sistem sona erdi.")
            oyun_bitti = True
        elif kasada_kalan >= hedef_kasa:
            print(f"Hedefe ulaştın! Toplam kasa: {kasada_kalan:.2f} TL. Oyun bitti.")
            oyun_bitti = True
        else:
            bahis_miktari *= risk_artis
            basamak += 1

        # Durumu kaydet (her basamakta)
        anlik_kayit = {
            'baslangic_kasa': toplam_kasa,
            'baslangic_tarihi': baslangic_tarihi,
            'kasada_kalan': kasada_kalan,
            'hedef_kasa': hedef_kasa,
            'risk_artis': risk_artis,
            'bahis_miktari': bahis_miktari,
            'toplam_kazanc': toplam_kazanc,
            'basamak': basamak,
            'kasalar': kasalar,
            'bahisler': bahisler
        }
        kayitlar = yukle_tum_oyunlar()
        if onceki_oyun:
            for i, oyun in enumerate(kayitlar):
                if oyun['baslangic_tarihi'] == onceki_oyun['baslangic_tarihi']:
                    kayitlar[i] = anlik_kayit
                    break
            else:
                kayitlar.append(anlik_kayit)
        else:
            kayitlar.append(anlik_kayit)
        kaydet_tum_oyunlar(kayitlar)

        sleep(0.3)

    rapor_yaz(anlik_kayit)

    # Telegram bildirim
    mesaj = (
        f"🏁 Oyun Sonu Raporu\n"
        f"Başlangıç Tarihi: {baslangic_tarihi}\n"
        f"Başlangıç Kasa: {toplam_kasa:.2f} TL\n"
        f"Toplam Kazanç: {toplam_kazanc:.2f} TL\n"
        f"Son Kasa: {kasada_kalan:.2f} TL\n"
        f"Basamak Sayısı: {basamak -1}\n"
        f"Hedef Kasa: {hedef_kasa:.2f} TL\n"
    )
    telegram_bildirim(mesaj)

    # Grafik kesin açılır
    plt.figure(figsize=(10,6))
    plt.plot(range(len(kasalar)), kasalar, marker='o', label='Kasa')
    plt.plot(range(len(bahisler)), bahisler, marker='x', label='Bahis Miktarı')
    plt.title('Bahis Sistemi Kasa ve Bahis Miktarı Grafiği')
    plt.xlabel('Basamak')
    plt.ylabel('TL')
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.show()

    # Tekrar sorusu kesin sorulur
    tekrar = input_yes_no("Oyunu tekrar oynamak ister misin? (evet/hayır): ")
    if tekrar:
        bahis_sistemi()
    else:
        print("Program sonlandırılıyor. İyi günler!")

def ana_menu():
    print("📊 Bahis Yönetim Sistemi\n")
    kayitlar = yukle_tum_oyunlar()
    if kayitlar:
        print("Geçmiş Oyunlar:")
        # Tarihe göre benzersiz oyunlar
        oyunlar_benzersiz = []
        tarih_set = set()
        for oyun in kayitlar:
            if oyun['baslangic_tarihi'] not in tarih_set:
                tarih_set.add(oyun['baslangic_tarihi'])
                oyunlar_benzersiz.append(oyun)
        for i, oyun in enumerate(oyunlar_benzersiz, start=1):
            print(f"{i}. Tarih: {oyun['baslangic_tarihi']}, Başlangıç Kasa: {oyun['baslangic_kasa']:.2f} TL, Son Kasa: {oyun['kasada_kalan']:.2f} TL, Basamak Sayısı: {oyun['basamak']-1}")
        secim = input("Geçmiş oyunlardan devam etmek için numara gir, yeni oyun için Enter tuşuna bas: ").strip()
        if secim.isdigit():
            secim = int(secim)
            if 1 <= secim <= len(oyunlar_benzersiz):
                secilen_oyun = oyunlar_benzersiz[secim -1]
                bahis_sistemi(secilen_oyun)
                return
    bahis_sistemi()

if __name__ == "__main__":
    ana_menu()
