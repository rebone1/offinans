# python "C:\Users\Lenovo\Desktop\test\Python\halkarzbot.py"
# python "C:\Users\ermeyen\Desktop\ermisim\test\Python\halkarzbot.py"


import math # Tavan/Taban hesaplaması için (kuv kuvvet)
import datetime # Tarih ve saat işlemleri için
import webbrowser # Bu satır kodunun en başında olmalı

# Ana çalışma blok
if __name__ == "__main__":
    # İlk açılacak site adresi
    ilk_site_adresi = "https://halkarz.com/" # Halk Arz ana sayfası

    # Kullanıcıya ilk siteyi açmak isteyip istemediğini sor
    secim_ilk_site = input(f"'{ilk_site_adresi}' adresini açmak ister misiniz? (E/H): -> ").strip().lower()

    # İlk sitenin açılmasını kontrol et
    if secim_ilk_site == 'e':
        try:
            webbrowser.open(ilk_site_adresi)
            print(f"'{ilk_site_adresi}' adresi varsayılan tarayıcınızda açılıyor...")
        except Exception as e:
            print(f"Hata oluştu: İlk site açılamadı. Hata: {e}")
    elif secim_ilk_site == 'h':
        print("İlk site açılmadı.")
    else:
        print("Geçersiz seçim. İlk site açılmadı.")

    print("-" * 30) # Siteler arasında ayırıcı

    # İkinci açılacak site adresi
    ikinci_site_adresi = "https://hesaptablosu.net/halka-arz-lot-hesaplama/" # Lot hesaplama sitesi

    # Kullanıcıya ikinci siteyi açmak isteyip istemediğini sor
    secim_ikinci_site = input(f"'{ikinci_site_adresi}' adresini açmak ister misiniz? (E/H): -> ").strip().lower()

    # İkinci sitenin açılmasını kontrol et
    if secim_ikinci_site == 'e':
        try:
            webbrowser.open(ikinci_site_adresi)
            print(f"'{ikinci_site_adresi}' adresi varsayılan tarayıcınızda açılıyor...")
        except Exception as e:
            print(f"Hata oluştu: İkinci site açılamadı. Hata: {e}")
    elif secim_ikinci_site == 'h':
        print("İkinci site açılmadı.")
    else:
        print("Geçersiz seçim. İkinci site açılmadı.")

def halka_arz_tam_analiz_v8(): # Versiyonu V8 olarak güncelledim
    """
    Kullanıcıdan tüm halka arz ve yatırım bilgilerini alır, otomatik ve detaylı hesaplamalar yapar,
    borsa komisyonlarını, iadeleri hesaplar (toplamı gösterir), tarih farkını bulur ve kapsamlı özet sunar.
    10 tavan ve 10 taban adım adım projeksiyonları Borsa Komisyonları dahil NET kar/zarar olarak gösterilir.
    EFT ücreti iade yapıldıysa 2 katına çıkar. Toplam net kar/zarar yüzdesel olarak da gösterilir.
    Her hesap için ne kadar para yatırıldığı bilgisi alınır ve toplamı gösterilir.
    """
    # Karşılama
    print("\n" + "=" * 70) # Yeni ayırıcı
    print("### Çoklu Hesap Halka Arz TAM Analiz Asistanı (V8) ###")
    print("Borsa komisyonları, EFT, kredi kartı giderleri ve İADELER dahil detaylı hesaplama.")
    print("Toplam Net Kar/Zarar yüzdesel olarak da gösterilir.")
    print("Hesap başına yatırılan para miktarı alınır ve toplamı gösterilir.")
    print("=" * 70) # Yeni ayırıcı

    # Bilgileri saklamak için değişkenler (Kullanıcıdan alınanlar)
    halka_arz_adi = None
    halka_arz_tarihi_str = None # Tarih string olarak saklanacak
    satis_liste_tarihi_str = None # Tarih string olarak saklanacak
    toplam_hesap_sayisi = None
    account_list = []
    halka_arz_fiyati = None
    kredi_karti_kullanildi_mi = None
    kredi_karti_tutari = None
    iade_yapildi = None # Genel iade durumu (Evet/Hayır/Belirtilmedi)
    alis_menusu = None
    anlik_fiyat = None # Anlık fiyat hala soruluyor (Satılmayanlar için ve kontekst)
    amount_transferred_per_account = {} # YENİ: {hesap_adı: yatırılan_miktar}

    # Bilgileri saklamak için değişkenler (Hesap bazında alınan/hesaplanan)
    maliyet = None # Halka arz fiyatı ile aynı
    lots_per_account = {} # {hesap_adı: lot_sayısı}
    sale_status_per_account = {} # {hesap_adı: "Satıldı"/"Satılmadı"/"Bilgi Yok"}
    selling_prices_per_account = {} # {hesap_adı: satış_fiyatı} (Eğer satıldıysa)
    price_used_for_pl_per_account = {} # {hesap_adı: kar/zarar_hesabında_kullanılan_fiyat} (Satış fiyatı veya anlık fiyat)
    profit_loss_per_account_brut = {} # {hesap_adı: brüt_kar_zarar} (Kullanılan fiyata göre, gider öncesi)
    commission_per_account = {} # {hesap_adı: komisyon_tutarı} (Alış+Satış)
    refund_per_account = {} # {hesap_adı: iade_miktarı}

    # Bilgileri saklamak için değişkenler (Otomatik hesaplananlar)
    total_allocated_lots = 0 # Hesap bazındaki lotların toplamı (varsayılan 0)
    cc_fee = 0.0 # Kredi kartı komisyonu (varsayılan 0)
    eft_fee = 0.0 # EFT/Transfer ücreti (varsayılan 0)
    total_commission = 0.0 # Tüm hesapların toplam borsa komisyonu (varsayılan 0)
    total_expenses = 0.0 # Toplam giderler (CC + EFT + Komisyon) (varsayılan 0)
    days_since_ipo = None # Halka arz tarihinden bu yana geçen gün sayısı
    total_refund = None # Tüm hesapların toplam iade miktarı
    total_cc_eft_fees = None # YENİ: Toplam CC ve EFT giderleri (Borsa komisyonu hariç)
    total_amount_transferred = None # YENİ: Hesaplara toplam yatırılan para

    # Hesaplama sonuçları için değişkenler
    total_cost = None # Toplam maliyet (toplam lot * maliyet)
    total_realized_brut_profit = 0.0 # Tüm hesapların brüt karlarının toplamı (varsayılan 0)
    total_realized_net_profit = None # Toplam net kar (giderler dahil)
    net_profit_percentage = None # YENİ: Toplam net karın toplam maliyete yüzdesi

    tavan_prices = {} # {tavan_sayısı: fiyat}
    tavan_net_profits = {} # {tavan_sayısı: net_kar_zarar}
    projected_price_10_tavan = None # 10 tavan sonrası potansiyel fiyat
    potential_net_profit_10_tavan = None
    projected_price_10_taban = None
    potential_net_profit_10_taban = None

    # YENİ: 0-Tavan/Taban net K/Z değişkenlerini burada initialize et
    net_profit_at_tavan_0 = None
    net_profit_at_taban_0 = None


    # --- Bilgi Toplama ---

    # 1. Halka arz ismini sorma (metin)
    print("\n>> 1/11 Halka Arz İsmi") # Adım sayısı güncellendi
    halka_arz_adi_input = input("Lütfen halka arzın ismini girin: -> ")
    halka_arz_adi = halka_arz_adi_input.strip() if halka_arz_adi_input.strip() else "Belirtilmedi"
    print(f"-> Alındı: '{halka_arz_adi}'")
    print("-" * 60)

    # 2. Halka arz başvuru tarihini sorma (metin)
    print("\n>> 2/11 Halka Arz Tarihi") # Adım sayısı güncellendi
    halka_arz_tarihi_str = input("Halka arzın başvuru başlangıç tarihi nedir? (GG.AA.YYYY formatında girin): -> ")
    if halka_arz_tarihi_str.strip() == "":
        halka_arz_tarihi_str = "Belirtilmedi"
    print(f"-> Alındı: '{halka_arz_tarihi_str}'")
    print("-" * 60)

    # 3. Hissenin liste olacağı tarihi sorma (metin)
    print("\n>> 3/11 Hisse Liste Tarihi") # Adım sayısı güncellendi
    satis_liste_tarihi_str = input("Hissenin borsada işlem görmeye başladığı (liste olduğu) tarih nedir? (GG.AA.YYYY formatında girin): -> ")
    if satis_liste_tarihi_str.strip() == "":
        satis_liste_tarihi_str = "Belirtilmedi"
    print(f"-> Alındı: '{satis_liste_tarihi_str}'")
    print("-" * 60)


    # 4. Toplam Hesap Sayısını Sorma ve Hesap İsimlerini Alma
    print("\n>> 4/11 Hesap Bilgileri") # Adım sayısı güncellendi
    # EFT Ücreti hesaplaması için burada toplam hesap sayısı alınmalı
    while toplam_hesap_sayisi is None or (isinstance(toplam_hesap_sayisi, int) and toplam_hesap_sayisi <= 0):
        hesap_sayisi_girisi = input("Toplam kaç farklı hesaptan işlem yapıyorsunuz? (Pozitif tam sayı): -> ")
        try:
            toplam_hesap_sayisi_aday = int(hesap_sayisi_girisi)
            if toplam_hesap_sayisi_aday < 0: # Negatif tam sayı kontrolü
                print("-> Geçersiz giriş: Hesap sayısı negatif olamaz.")
                toplam_hesap_sayisi = None # Döngüyü devam ettir
            elif toplam_hesap_sayisi_aday == 0:
                print("-> Hesap sayısı sıfır olamaz.")
                toplam_hesap_sayisi = None # Döngüyü devam ettir
            else: # Geçerli pozitif tam sayı ise
                toplam_hesap_sayisi = toplam_hesap_sayisi_aday # Doğru değeri ata
                print(f"-> {toplam_hesap_sayisi} hesap tanımlanacak.")

                # EFT Ücretini hesapla: (Hesap Sayısı - 1) * 6.40 (Bu şimdilik tek yönlü EFT ücreti)
                if toplam_hesap_sayisi >= 1:
                    eft_fee = (toplam_hesap_sayisi - 1) * 6.40
                    if toplam_hesap_sayisi == 1:
                        print(f"-> Hesap sayısı 1 olduğu için EFT/Transfer Gideri (Tek Yön): {eft_fee:.2f} TL") # Bu 0.00 olacak
                    else:
                        print(f"-> Hesaplanan EFT/Transfer Gideri (Tek Yön) (({toplam_hesap_sayisi} - 1) * 6.40 TL): {eft_fee:.2f} TL")
                # Eğer toplam_hesap_sayisi None kalırsa, eft_fee varsayılan 0.0'da kalır, bu da doğru.

        except ValueError:
            print("-> Geçersiz giriş: Lütfen geçerli bir pozitif tam sayı girin.")
            toplam_hesap_sayisi = None # Döngüyü devam ettir

    # Hesap sayısı başarıyla alındıysa ve > 0 ise, isimleri al
    if toplam_hesap_sayisi is not None and toplam_hesap_sayisi > 0:
        print("\nLütfen her bir hesabın adını veya numarasını girin:")
        for i in range(toplam_hesap_sayisi):
            while True:
                account_name = input(f"-> Hesap {i + 1}/{toplam_hesap_sayisi} Adı/Numarası: -> ").strip()
                if account_name:
                    # Aynı isimden varsa uyarı verilebilir ama şimdilik ekleyelim
                    account_list.append(account_name)
                    # İade miktarı için varsayılan None ata - Sadece genel iade evet denirse sonra sorulacak
                    refund_per_account[account_name] = None # Başlangıçta iade bilinmiyor, sonra sorulacak veya 0/None kalacak
                    # Yatırılan para için varsayılan None ata
                    amount_transferred_per_account[account_name] = None # Başlangıçta yatırılan para bilinmiyor
                    break
                else:
                    print("-> Hesap adı/numarası boş bırakılamaz.")

        print(f"-> Tanımlanan hesaplar: {', '.join(account_list)}")
    # else: Hesap sayısı alınamadı veya 0. account_list boş kalır.
    print("-" * 60)


    # 5. Halka arz fiyatını sorma (sayı - ondalıklı olabilir)
    print("\n>> 5/11 Halka Arz Fiyatı") # Adım sayısı güncellendi
    while halka_arz_fiyati is None or (isinstance(halka_arz_fiyati, float) and halka_arz_fiyati <= 0):
        fiyat_girisi = input("Hisse halka arz fiyatı kaç TL? (Pozitif sayı): -> ").strip()
        try:
            halka_arz_fiyati = float(fiyat_girisi)
            if halka_arz_fiyati is not None and halka_arz_fiyati <= 0:
                print("-> Geçersiz giriş: Fiyat sıfırdan büyük olmalıdır.")
                halka_arz_fiyati = None
            else:
                maliyet = halka_arz_fiyati # Maliyet, halka arz fiyatı ile aynıdır
                if maliyet is not None: print(f"-> Alındı: {maliyet:.2f} TL. Maliyet olarak kaydedildi.")
        except ValueError:
            print("-> Geçersiz giriş: Lütfen geçerli bir sayı girin.")
            halka_arz_fiyati = None
            maliyet = None
    print("-" * 60)
    
     # YENİ EKLEME: Halka arz fiyatı alındıktan sonra 10 tavan ve 10 taban fiyatlarını göster
    if halka_arz_fiyati is not None and halka_arz_fiyati > 0:
        print("\n### Halka Arz Fiyatına İstinaden Tavan ve Taban Fiyatları ###")
        print("=" * 60)
        
        # 10 Tavan Fiyatları
        print("\n** 10 TAVAN FİYATLARI **")
        current_tavan_price = halka_arz_fiyati
        print(f"0. Tavan (Halka Arz Fiyatı): {current_tavan_price:.2f} TL")
        for i in range(1, 11):
            current_tavan_price *= 1.10
            print(f"{i}. Tavan: {current_tavan_price:.2f} TL")
        
        # 10 Taban Fiyatları
        print("\n** 10 TABAN FİYATLARI **")
        current_taban_price = halka_arz_fiyati
        print(f"0. Taban (Halka Arz Fiyatı): {current_taban_price:.2f} TL")
        for i in range(1, 11):
            current_taban_price *= 0.90
            current_taban_price = max(0, current_taban_price)  # Fiyat 0'ın altına düşemez
            print(f"{i}. Taban: {current_taban_price:.2f} TL")
        
        print("=" * 60)
        print("-" * 60)
    # 6. Kredi kartı kullanılıp kullanılmadığını sorma ve tutarı alma
    print("\n>> 6/11 Kredi Kartı Kullanımı") # Adım sayısı güncellendi
    cc_kullanimi_girisi = input("Alım işlemi için kredi kartı kullanıldı mı? (E/H/Boş): -> ").strip().lower()
    if cc_kullanimi_girisi in ["e", "evet"]:
        kredi_karti_kullanildi_mi = "Evet"
        print("-> Kaydedildi: Evet")

        # Eğer kredi kartı kullanıldıysa tutarı sor
        print("\n>> 6a/11 Kredi Kartı Çekim Tutarı") # Adım sayısı güncellendi
        while kredi_karti_tutari is None or (isinstance(kredi_karti_tutari, float) and kredi_karti_tutari < 0):
            cc_tutar_girisi = input("Kredi kartından toplam ne kadar çekim yapıldı? (Sayı): -> ").strip()
            if cc_tutar_girisi == "":
                kredi_karti_tutari = None # Boş bırakıldıysa None yap
                cc_fee = None # Tutar None ise komisyon da None
                print("-> Kredi kartı çekim tutarı boş bırakıldı.")
                break # Döngüden çık

            try:
                kredi_karti_tutari = float(cc_tutar_girisi)
                if kredi_karti_tutari < 0:
                    print("-> Geçersiz giriş: Tutar negatif olamaz.")
                    kredi_karti_tutari = None
                else:
                    # Kredi kartı komisyonunu hesapla
                    cc_fee = kredi_karti_tutari * 0.039
                    print(f"-> Alındı: {kredi_karti_tutari:.2f} TL")
                    print(f"-> Hesaplanan Kredi Kartı Komisyon Gideri (%3.90): {cc_fee:.2f} TL")
                    break # Geçerli giriş alındı, döngüden çık
            except ValueError:
                print("-> Geçersiz giriş: Lütfen geçerli bir sayı girin veya boş bırakın.")
                kredi_karti_tutari = None
                cc_fee = None

    elif cc_kullanimi_girisi in ["h", "hayir"]:
        kredi_karti_kullanildi_mi = "Hayır"
        print("-> Kaydedildi: Hayır")
        kredi_karti_tutari = 0.0 # Kredi kartı kullanılmadıysa tutar 0
        cc_fee = 0.0 # Kredi kartı kullanılmadıysa komisyon 0
    elif cc_kullanimi_girisi == "":
        kredi_karti_kullanildi_mi = "Belirtilmedi"
        print("-> Kredi kartı kullanımı boş bırakıldı.")
        kredi_karti_tutari = None
        cc_fee = None
    else:
        kredi_karti_kullanildi_mi = "Geçersiz Giriş"
        print("-> Geçersiz giriş: 'Evet' veya 'Hayır' (E/H) bekleniyordu.")
        kredi_karti_tutari = None
        cc_fee = None

    print("-" * 60)

    # 7. İade yapılıp yapılmadığını sorma (metin - E/H) - Genel iade durumu
    print("\n>> 7/11 İade Bilgisi (Genel Durum)") # Adım sayısı güncellendi
    iade_girisi = input("Hissede iade (kalan para) yapıldı mı? (E: Evet, H: Hayır, Boş: Bilgi Yok): -> ").strip().lower()
    if iade_girisi in ["e", "evet"]:
        iade_yapildi = "Evet"
        print("-> Kaydedildi: Evet")
        # YENİ: Eğer iade yapıldıysa EFT ücretini ikiye katla (tek yönlü hesaplanmıştı)
        if eft_fee is not None and toplam_hesap_sayisi is not None and toplam_hesap_sayisi > 0:
             print(f"-> Genel iade 'Evet' olarak belirtildi. EFT/Transfer Gideri ({eft_fee:.2f} TL) ikiye katlanıyor...")
             eft_fee *= 2
             print(f"-> Güncellenmiş EFT/Transfer Toplam Gideri: {eft_fee:.2f} TL")

    elif iade_girisi in ["h", "hayir"]:
        iade_yapildi = "Hayır"
        print("-> Kaydedildi: Hayır")
        # EFT ücreti zaten tek yönlü hesaplandı, değişiklik yok.
    elif iade_girisi == "":
        iade_yapildi = "Belirtilmedi"
        print("-> Kredi kartı kullanımı boş bırakıldı.")
        # EFT ücreti zaten tek yönlü hesaplandı, değişiklik yok.
    else:
        iade_yapildi = "Geçersiz Giriş"
        print("-> Geçersiz giriş: 'Evet' veya 'Hayır' (E/H) bekleniyordu.")
        # EFT ücreti zaten tek yönlü hesaplandı, değişiklik yok.

    print(f"-> Kaydedildi: {iade_yapildi}")
    print("-" * 60)

    # 8. Alış menüsünü sorma (metin - H/A)
    print("\n>> 8/11 Alış Menüsü Bilgisi") # Adım sayısı güncellendi
    menu_girisi = input("Hisse alımı Halka Arz menüsünden mi yapıldı, yoksa normal Hisse Alış menüsünden mi? (H/A/Boş): -> ").strip().lower()
    if menu_girisi in ["h", "halka arz"]:
        alis_menusu = "Halka Arz Menüsü"
    elif menu_girisi in ["a", "hisse alis"]:
        alis_menusu = "Hisse Alış Menüsü"
    elif menu_girisi == "":
        alis_menusu = "Belirtilmedi"
    else:
        alis_menusu = "Geçersiz Giriş"
        print("-> Geçersiz giriş: 'Halka Arz' veya 'Hisse Alış' (H/A) bekleniyordu.")
    print(f"-> Kaydedildi: {alis_menusu}")
    print("-" * 60)

    # 9. Anlık fiyatı sorma (sayı - ondalıklı olabilir)
    # Bu fiyat, satılmayan hesapların güncel değeri için kullanılacak.
    print("\n>> 9/11 Anlık Hisse Fiyatı") # Adım sayısı güncellendi
    print("Not: Bu fiyat, satılmayan hesapların güncel durumunu hesaplamak için kullanılır.")
    while anlik_fiyat is None or (isinstance(anlik_fiyat, float) and anlik_fiyat < 0):
        anlik_fiyat_girisi = input("Hissenin şu anki (anlık) fiyatı kaç TL? (Sayı): -> ").strip()
        if anlik_fiyat_girisi == "":
            anlik_fiyat = None
            print("-> Anlık fiyat boş bırakıldı.")
            break

        try:
            anlik_fiyat = float(anlik_fiyat_girisi)
            if anlik_fiyat < 0:
                print("-> Geçersiz giriş: Fiyat negatif olamaz.")
                anlik_fiyat = None
            else:
                print(f"-> Alındı: {anlik_fiyat:.2f} TL")
                break
        except ValueError:
            print("-> Geçersiz giriş: Lütfen geçerli bir sayı girin veya boş bırakın.")
            anlik_fiyat = None
    print("-" * 60)

    # 10. Her Hesaba Düşen Lot Sayısını, Satış Durumu/Fiyatını, İade Miktarını VE YATIRILAN PARAYI Alma - DÖNGÜ GÜNCELLENDİ
    print("\n>> 10/11 Hesap Bazında Bilgiler (Lot, Satış, İade, Yatırılan Para)") # Adım sayısı güncellendi
    print("Lütfen her bir hesabın bilgilerini girin.")
    if not account_list:
        print("-> Hata: Hesap listesi oluşturulamadı. Bilgiler alınamıyor.")
    else:
        temp_total_lots = 0 # Geçici toplam lot hesapla
        for account_name in account_list:
            print(f"\n--- Hesap: '{account_name}' ---")

            # YENİ: Hesap başına ne kadar para yatırıldığını sor
            amount_transferred = None
            while amount_transferred is None or (isinstance(amount_transferred, float) and amount_transferred < 0):
                 amount_transfer_input = input(f"-> '{account_name}' hesabına bu halka arz için ne kadar para YATIRDINIZ? (Sayı): -> ").strip()
                 if amount_transfer_input == "":
                     amount_transferred = None # Boş bırakıldıysa None yap
                     amount_transferred_per_account[account_name] = None
                     print("-> Yatırılan para miktarı boş bırakıldı.")
                     break # Döngüden çık
                 try:
                     amount_transferred = float(amount_transfer_input)
                     if amount_transferred < 0:
                         print("-> Geçersiz giriş: Yatırılan miktar negatif olamaz.")
                         amount_transferred = None
                     else:
                         amount_transferred_per_account[account_name] = amount_transferred
                         print(f"-> Kaydedildi: {amount_transferred:.2f} TL yatırıldı.")
                         break # Geçerli giriş alındı, döngüden çık
                 except ValueError:
                     print("-> Geçersiz giriş: Lütfen geçerli bir sayı girin veya boş bırakın.")
                     amount_transferred = None
                     amount_transferred_per_account[account_name] = None # Hatalı girişde None kalmalı


            # Lot sayısını al
            lot = None
            while lot is None or (isinstance(lot, int) and lot < 0):
                lot_girisi = input(f"-> '{account_name}' hesabına düşen lot sayısı (Tam sayı): -> ").strip()
                try:
                    lot = int(lot_girisi)
                    if lot < 0:
                        print("-> Geçersiz giriş: Lot sayısı negatif olamaz.")
                        lot = None
                    else:
                        lots_per_account[account_name] = lot
                        temp_total_lots += lot # Geçici toplama ekle
                        print(f"-> Kaydedildi: {lot} lot.")
                except ValueError:
                    print("-> Geçersiz giriş: Lütfen sadece tam sayı girin.")
                    lot = None # Hata durumında None yap

            # Satış durumu/fiyatını al (SADECE lot > 0 ise soralım)
            if lot is not None and lot > 0:
                sale_status_input = None
                while sale_status_input is None:
                    sale_status_input = input(f"-> '{account_name}' hesabındaki {lot} lot satıldı mı? (E: Evet, H: Hayır, Boş: Bilgi Yok): -> ").strip().lower()

                    if sale_status_input in ["e", "evet"]:
                        sale_status_per_account[account_name] = "Satıldı"
                        print("-> Satış durumu: Satıldı olarak kaydedildi.")
                        # Satış fiyatını sor
                        selling_price = None
                        while selling_price is None or (isinstance(selling_price, float) and selling_price < 0):
                             selling_price_girisi = input(f"-> '{account_name}' hesabındaki lotlar hangi fiyattan SATILDI? (Sayı): -> ").strip()
                             try:
                                 selling_price = float(selling_price_girisi)
                                 if selling_price < 0:
                                     print("-> Geçersiz giriş: Fiyat negatif olamaz.")
                                     selling_price = None
                                 else:
                                     selling_prices_per_account[account_name] = selling_price
                                     price_used_for_pl_per_account[account_name] = selling_price # Satıldıysa satış fiyatını kullan
                                     print(f"-> Kaydedildi: {selling_price:.2f} TL satış fiyatı. Bu fiyat kullanılacak.")
                                     break # İç döngüden çık
                             except ValueError:
                                 print("-> Geçersiz giriş: Lütfen geçerli bir sayı girin.")
                                 selling_price = None
                                 selling_prices_per_account[account_name] = None
                                 sale_status_per_account[account_name] = "Geçersiz Satış Fiyatı" # Durumu güncelle
                                 price_used_for_pl_per_account[account_name] = None # Kullanılacak fiyat None
                        sale_status_input = "valid" # Ana döngüden çıkmek için

                    elif sale_status_input in ["h", "hayir"]:
                        sale_status_per_account[account_name] = "Satılmadı"
                        print("-> Satış durumu: Satılmadı olarak kaydedildi.")
                        selling_prices_per_account[account_name] = None # Satılmadıysa satış fiyatı yok
                        # Satılmadıysa anlık fiyatı kullan (eğer anlik_fiyat alındıysa)
                        if anlik_fiyat is not None:
                            price_used_for_pl_per_account[account_name] = anlik_fiyat
                            print(f"-> Satılmadığı için güncel durum için Anlık Fiyat ({anlik_fiyat:.2f} TL) kullanılacak.")
                        else:
                            price_used_for_pl_per_account[account_name] = None
                            print("-> Anlik fiyat girilmediği için güncel durum hesaplanamıyor.")
                        sale_status_input = "valid" # Ana döngüden çıkmak için

                    elif sale_status_input == "":
                        sale_status_per_account[account_name] = "Bilgi Yok"
                        print("-> Satış durumu: Bilgi Yok olarak kaydedildi.")
                        selling_prices_per_account[account_name] = None
                        price_used_for_pl_per_account[account_name] = None # Bilgi yoksa fiyat da yok
                        sale_status_input = "valid" # Ana döngüden çıkmak için

                    else:
                        print("-> Geçersiz satış durumu girişi: 'E', 'H' veya boş bekleniyordu.")
                        sale_status_input = None # Döngüyü devam ettir
                        sale_status_per_account[account_name] = "Geçersiz Durum Girişi" # Durumu güncelle
                        selling_prices_per_account[account_name] = None
                        price_used_for_pl_per_account[account_name] = None


                # Hesap Bazında Brüt Kar/Zararı Hesapla (Eğer tüm bilgiler geçerliyse: lot, kullanılacak fiyat, maliyet)
                # lot None değilse (çünkü döngüde tam sayı alındı), price_used None olabilir. maliyet None olabilir.
                if lot is not None and price_used_for_pl_per_account.get(account_name) is not None and maliyet is not None:
                    # Hesap başı brüt kar/zarar: (Kullanılan Fiyat - Maliyet) * Lot
                    acc_brut_pl = (price_used_for_pl_per_account[account_name] - maliyet) * lot
                    profit_loss_per_account_brut[account_name] = acc_brut_pl
                else:
                    profit_loss_per_account_brut[account_name] = None # Hesap başı brüt kar hesaplanamadı


                # Hesap Bazında Borsa Komisyonu Hesaplama (SADECE lot > 0 ve maliyet belli ise)
                account_commission = None # Varsayılan olarak hesaplanamadı

                if lot is not None and lot > 0 and maliyet is not None:
                    purchase_value = maliyet * lot
                    buy_commission = purchase_value * 0.002 # Binde 2 alış komisyonu
                    account_commission = buy_commission # Başlangıçta sadece alış komisyonu

                    # Eğer hesap satıldıysa VE satış fiyatı geçerliyse, satış komisyonunu ekle
                    if sale_status_per_account.get(account_name) == "Satıldı":
                         selling_price = selling_prices_per_account.get(account_name)
                         if selling_price is not None:
                              selling_value = selling_price * lot
                              sell_commission = selling_value * 0.002 # Binde 2 satış komisyonu
                              account_commission += sell_commission # Satış komisyonunu ekle
                              # print(f"-> Hesaplanan Komisyon ({account_name}): Alış ({buy_commission:.2f}) + Satış ({sell_commission:.2f}) = {account_commission:.2f} TL")
                         else:
                             # Satıldı dendi ama satış fiyatı alınamadı, sadece alış komisyonu geçerli.
                             # account_commission zaten sadece alış komisyonu.
                             print(f"-> Satıldı olarak belirtildi ancak geçerli satış fiyatı yok. ({account_name}) için sadece alış komisyonu ({buy_commission:.2f} TL) hesaplandı.")
                    else: # Satılmadıysa veya bilgi yoksa, account_commission sadece alış komisyonu olarak kalır.
                         print(f"-> Hesaplanan Komisyon ({account_name}): Alış ({buy_commission:.2f} TL)")

                elif lot is not None and lot == 0: # Lot 0 ise komisyon 0
                    account_commission = 0.0
                    # print(f"-> Lot sayısı 0 olduğu için komisyon ({account_name}): 0.00 TL") # Lot 0 mesajı yukarıda var

                # Komisyonu kaydet
                commission_per_account[account_name] = account_commission
                if account_commission is not None:
                    print(f"-> Hesaplanan Komisyon ({account_name}): {account_commission:.2f} TL")
                elif lot is not None and lot > 0: # Lot > 0 ama komisyon hesaplanamadıysa bilgi ver
                    # print(f"-> Komisyon hesaplanamadı ({account_name}) (Lot > 0 ama Maliyet eksik veya Satıldıysa Satış Fiyatı eksik).") # Zaten Kar/Zarar hesaplanamayacağı mesajı çıkacak.
                    pass

            elif lot is not None and lot == 0: # Lot 0 ise durumlar
                # Lot 0 ise satış durumu/fiyatı sormaya gerek yok, kar/zarar 0, komisyon 0
                sale_status_per_account[account_name] = "Lot Yok"
                selling_prices_per_account[account_name] = None
                price_used_for_pl_per_account[account_name] = None
                profit_loss_per_account_brut[account_name] = 0.0 # Lot 0 ise kar/zarar 0
                commission_per_account[account_name] = 0.0 # Lot 0 ise komisyon 0
                # Lot 0 ise iade miktarı da 0'dır.
                refund_per_account[account_name] = 0.0
                print("-> Lot sayısı 0 olduğu için satış bilgisi, komisyon ve iade sorulmadı. K/Z: 0.00 TL, Komisyon: 0.00 TL, İade: 0.00 TL")

            # Hesap Bazında İade Miktarı Sorma (SADECE GENEL İADE EVET İSE ve lot > 0 ise)
            # Not: Lot 0 ise yukarıdaki elif'te iade 0 kaydedildi. Lot None ise zaten buraya gelmez.
            # Sadece genel olarak iade yapıldıysa ve bu hesapta lot > 0 ise iade miktarını soralım
            # refund_per_account[account_name] zaten döngü başında None atandı.
            if iade_yapildi == "Evet" and lot is not None and lot > 0:
                 refund = None # Bu hesap için iade miktarı
                 while refund is None or (isinstance(refund, float) and refund < 0):
                     refund_girisi = input(f"-> '{account_name}' hesabına ne kadar iade yapıldı? (Sayı): -> ").strip()
                     if refund_girisi == "":
                          refund = None # Boş bırakıldıysa None yap
                          print("-> İade miktarı boş bırakıldı.")
                          break # Döngüden çık
                     try:
                         refund = float(refund_girisi)
                         if refund < 0:
                              print("-> Geçersiz giriş: İade miktarı negatif olamaz.")
                              refund = None
                         else:
                              refund_per_account[account_name] = refund
                              print(f"-> Kaydedildi: {refund:.2f} TL iade.")
                              break # Geçerli giriş alındı, döngüden çık
                     except ValueError:
                         print("-> Geçersiz giriş: Lütfen geçerli bir sayı girin veya boş bırakın.")
                         refund = None

            # elif iade_yapildi == "Evet" and lot is None: # Genel iade evet ama lot bilgisi yoksa bu hesap için iade None kalmalı
            #     pass # Zaten None olarak başladı veya hiç buraya gelmedi.
            # else: Genel iade "Hayır", "Belirtilmedi", "Geçersiz Giriş" ise veya lot None ise, bu hesaba iade sorulmaz ve None kalır (varsayılan None veya 0.0).


        # Döngü bittikten sonra toplam lotu ata
        total_allocated_lots = temp_total_lots
        print(f"\n-> Tüm hesaplara düşen toplam lot: {total_allocated_lots}")

        # YENİ: Döngü bittikten sonra toplam yatırılan parayı hesapla
        valid_transfers = [t for t in amount_transferred_per_account.values() if t is not None]
        if valid_transfers:
            total_amount_transferred = sum(valid_transfers)
            # print(f"-> Hesaplanan Toplam Yatırılan Para: {total_amount_transferred:.2f} TL") # Özette göstereceğiz
        else:
             total_amount_transferred = None
             # print("-> Toplam yatırılan para hesaplanamadı (Girişler eksik/geçersiz).")

    print("-" * 60)


    # --- Hesaplamalar ---

    print("\n### Hesaplamalar ###")

    # YENİ: Toplam İade Miktarını Hesapla
    # refund_per_account sözlüğündeki geçerli (None olmayan) iadeleri topla
    valid_refunds = [r for r in refund_per_account.values() if r is not None]
    if valid_refunds:
        total_refund = sum(valid_refunds)
        # print(f"-> Hesaplanan Toplam İade Miktarı: {total_refund:.2f} TL") # Özette göstereceğiz
    else:
        # Eğer genel iade evet dendi ama hiç geçerli iade girilmediyse, toplam iade 0 olabilir.
        # Veya genel iade hayır/belirtilmediyse de toplam iade 0 olabilir.
        # total_refund None kalır eğer valid_refunds boşsa (yani hiç geçerli sayı girilmediyse)
        # Eğer genel iade evet dendi ama hiç geçerli iade alınamadıysa, 0 gösterelim.
        if iade_yapildi == "Evet":
            total_refund = 0.0
            # print(f"-> Genel iade 'Evet' dendi ancak hiç geçerli iade miktarı girilmedi. Toplam İade: 0.00 TL") # Özette göstereceğiz
        else:
            total_refund = None # Genel iade hayır/belirtilmediyse toplam iade bilgisi yok
            # print("-> Toplam iade miktarı hesaplanamadı (İade yapılmadı veya bilgiler eksik).") # Özette göstereceğiz


    # YENİ: Toplam Borsa Komisyonunu Hesapla
    # commission_per_account sözlüğündeki geçerli (None olmayan) komisyonları topla
    valid_commissions = [c for c in commission_per_account.values() if c is not None]
    if valid_commissions:
        total_commission = sum(valid_commissions)
        print(f"-> Hesaplanan Toplam Borsa Komisyonu: {total_commission:.2f} TL")
    else:
        total_commission = None # Hiçbir komisyon hesaplanamadysa None yap
        print("-> Toplam borsa komisyonu hesaplanamadı (Hesap bazında komisyonlar eksik/geçersiz).")


    # YENİ: Toplam CC ve EFT Giderlerini Ayır (Projeksiyon K/Z hesabı için)
    calculated_cc_eft = []
    if cc_fee is not None: calculated_cc_eft.append(cc_fee)
    if eft_fee is not None: calculated_cc_eft.append(eft_fee) # EFT ücreti burada güncellenmiş haliyle kullanılacak

    if calculated_cc_eft:
        total_cc_eft_fees = sum(calculated_cc_eft)
        # print(f"-> Hesaplanan Toplam CC ve EFT Giderleri: {total_cc_eft_fees:.2f} TL") # Sadece iç hesaplama
    else:
        total_cc_eft_fees = None
        # print("-> Toplam CC ve EFT Giderleri hesaplanamadı.")


    # Toplam Giderleri Hesapla (CC + EFT + Toplam Gerçekleşen Komisyon)
    # Giderleri toplarken None olanları hariç tutalım.

    calculated_expenses = []
    # total_cc_eft_fees None değilse (yani CC veya EFT'den en az biri hesaplandıysa)
    if total_cc_eft_fees is not None: calculated_expenses.append(total_cc_eft_fees)

    # total_commission None değilse (yani en az 1 hesapta komisyon hesaplandıysa) ekle
    if total_commission is not None:
        calculated_expenses.append(total_commission)

    # Eğer hiç hesaplanabilen gider varsa (calculated_expenses listesi boş değilse)
    if calculated_expenses:
        total_expenses = sum(calculated_expenses)
        print(f"-> Hesaplanan Toplam Giderler (CC + EFT + Komisyon): {total_expenses:.2f} TL")
    else:
        total_expenses = None # Hiçbir gider hesaplanamadysa None yap
        print("-> Toplam giderler hesaplanamadı (Gider bilgileri eksik/geçersiz).")


    # Toplam Maliyet Hesaplama (Toplam lot ve maliyet belliyse)
    if total_allocated_lots is not None and maliyet is not None:
        total_cost = total_allocated_lots * maliyet
        print(f"-> Hesaplanan Toplam Maliyet : {total_cost:.2f} TL")
    else:
        total_cost = None
        print("-> Toplam maliyet hesaplanamadı (Toplam Lot veya Maliyet eksik).")


    # Toplam Gerçekleşen/Güncel Brüt Kar/Zarar (Tüm hesapların brüt karlarının toplamı)
    # profit_loss_per_account_brut sözlüğündeki geçerli (None olmayan) değerleri topla
    valid_brut_profits = [p for p in profit_loss_per_account_brut.values() if p is not None]
    if valid_brut_profits:
        total_realized_brut_profit = sum(valid_brut_profits)
        if total_realized_brut_profit >= 0:
            print(f"-> Hesaplanan Toplam Brüt KAR (Gerçekleşen/Güncel): +{total_realized_brut_profit:.2f} TL")
        else:
            print(f"-> Hesaplanan Toplam Brüt ZARAR (Gerçekleşen/Güncel): {total_realized_brut_profit:.2f} TL")
    else:
        total_realized_brut_profit = None # Toplam brüt hesaplanamadysa None yap
        print("-> Toplam gerçekleşen/güncel brüt kar/zarar hesaplanamadı (Hesap başı brüt karlar eksik).")


    # Toplam Gerçekleşen/Güncel NET Kar/Zarar (Giderler Dahil)
    # Toplam gerçekleşen/güncel brüt kar ve toplam giderler belli ise
    if total_realized_brut_profit is not None and total_expenses is not None:
        total_realized_net_profit = total_realized_brut_profit - total_expenses
        if total_realized_net_profit >= 0:
            print(f"-> Hesaplanan Toplam NET KAR (Gerçekleşen/Güncel): +{total_realized_net_profit:.2f} TL")
        else:
            print(f"-> Hesaplanan Toplam NET ZARAR (Gerçekleşen/Güncel): {total_realized_net_profit:.2f} TL")
    else:
        total_realized_net_profit = None # Net kar hesaplanamadysa None yap
        print("-> Toplam net kar/zarar (gerçekleşen/güncel) hesaplanamadı (Toplam Brüt K/Z veya Toplam Giderler eksik).")

    # YENİ: Toplam Net Kar Yüzdesi Hesaplama
    if total_realized_net_profit is not None and total_cost is not None and total_cost > 0:
         net_profit_percentage = (total_realized_net_profit / total_cost) * 100
         if net_profit_percentage >= 0:
              print(f"-> Hesaplanan TOPLAM Yüzdesel NET KAR (Gerçekleşen/Güncel): +%{net_profit_percentage:.2f}")
         else:
              print(f"-> Hesaplanan TOPLAM Yüzdesel NET ZARAR (Gerçekleşen/Güncel): %{net_profit_percentage:.2f}")
    elif total_realized_net_profit is not None and (total_cost is None or total_cost <= 0):
        print(f"-> Toplam yüzdesel net kar/zarar hesaplanamadı (Toplam Maliyet eksik/geçersiz).")
    elif total_realized_net_profit is None:
        print(f"-> Toplam yüzdesel net kar/zarar hesaplanamadı (Toplam Net K/Z eksik).")


    print("-" * 70)

    # --- 10-Tavan Adım Adım Fiyat ve NET Kar/Zarar Projeksiyonu ---
    print("\n### 10-Tavan Adım Adım Fiyat ve NET Kar/Zarar Projeksiyonu ###")
    if halka_arz_fiyati is not None and halka_arz_fiyati > 0:
        current_price = halka_arz_fiyati
        tavan_prices[0] = current_price

        # 0. Tavan net karı hesaplanabilir mi?      
        calculated_net_profit_at_tavan_0 = None # Use a local variable for calculation result
        if maliyet is not None and total_allocated_lots is not None and total_cc_eft_fees is not None:
            if maliyet > 0 and total_allocated_lots >= 0:
                potential_buy_commission_at_maliyet = maliyet * total_allocated_lots * 0.002
                calculated_net_profit_at_tavan_0 = -total_cc_eft_fees - potential_buy_commission_at_maliyet

        # Assign the calculated value to the main variable
        net_profit_at_tavan_0 = calculated_net_profit_at_tavan_0


        print(f"-> Halka Arz Fiyatı (0. Tavan): {current_price:.2f} TL")
        # YENİ: 0-Tavan net kar/zarar yazdırma mantığı güncellendi
        if net_profit_at_tavan_0 is not None:
            if net_profit_at_tavan_0 >= 0:
                 print(f"   (NET KAR: +{net_profit_at_tavan_0:.2f} TL)")
            else:
                 print(f"   (NET ZARAR: {net_profit_at_tavan_0:.2f} TL)")
        else: # Eğer hesaplanamadıysa
             print("   (NET K/Z: Hesaplama bilgileri eksik/geçersiz)")


        # Projeksiyon için gerekli diğer bilgiler belli mi?
        # Toplam lot > 0 olmalı, maliyet > 0 olmalı, toplam CC+EFT giderleri belli olmalı.
        if total_allocated_lots is not None and total_allocated_lots > 0 and maliyet is not None and maliyet > 0 and total_cc_eft_fees is not None:
            current_price_step = halka_arz_fiyati # Adım adım artacak fiyatı takip etmek için değişken

            for i in range(1, 11): # 1. tavandan 10. tavana kadar
                current_price_step *= 1.10 # %10 artış
                tavan_prices[i] = current_price_step

                # Bu tavan noktasındaki potansiyel brüt karı hesapla
                potential_brut_profit_at_tavan_i = (current_price_step - maliyet) * total_allocated_lots

                # YENİ: Bu tavan noktasındaki potansiyel borsa komisyonunu hesapla (Alış + Satış)
                potential_buy_commission_at_maliyet = maliyet * total_allocated_lots * 0.002
                potential_sell_commission_at_price = current_price_step * total_allocated_lots * 0.002
                potential_commission_at_price = potential_buy_commission_at_maliyet + potential_sell_commission_at_price


                # YENİ: Bu tavan noktasındaki potansiyel net karı hesapla (Brüt Kar - CC+EFT Giderleri - Potansiyel Komisyon)
                potential_net_profit_at_tavan_i = potential_brut_profit_at_tavan_i - total_cc_eft_fees - potential_commission_at_price

                tavan_net_profits[i] = potential_net_profit_at_tavan_i # Her tavanın net karını kaydet

                # Sonucu yazdır
                if potential_net_profit_at_tavan_i >= 0:
                    print(f"-> {i}. Tavan Sonrası Potansiyel Fiyat: {current_price_step:.2f} TL   (NET KAR: +{potential_net_profit_at_tavan_i:.2f} TL)")
                else:
                    print(f"-> {i}. Tavan Sonrası Potansiyel Fiyat: {current_price_step:.2f} TL   (NET ZARAR: {potential_net_profit_at_tavan_i:.2f} TL)")

            # 10. tavandaki final potansiyel değerleri al
            projected_price_10_tavan = tavan_prices.get(10)
            potential_net_profit_10_tavan = tavan_net_profits.get(10)

        else: # Projeksiyon hesaplama için gerekli bilgiler tam değilse (Loop dışı)
            print("-> Projeksiyon hesaplamaları için gerekli bilgiler (Toplam Lot > 0, Maliyet > 0, Toplam CC+EFT Giderleri) eksik/geçersiz.")
            projected_price_10_tavan = None
            potential_net_profit_10_tavan = None


    else: # Halka arz fiyatı yok veya <= 0 ise
        projected_price_10_tavan = None
        potential_net_profit_10_tavan = None
        print("-> 10 tavan fiyat projeksiyonu yapılamadı (Halka Arz Fiyatı eksik/geçersiz).")

    print("-" * 60)

    # --- 10-Taban Adım Adım Fiyat ve NET Kar/Zarar Projeksiyonu ---
    print("\n### 10-Taban Adım Adım Fiyat ve NET Kar/Zarar Projeksiyonu ###")
    if halka_arz_fiyati is not None and halka_arz_fiyati > 0:
        current_price_taban = halka_arz_fiyati
        # 0. Taban net karı hesaplanabilir mi?
        calculated_net_profit_at_taban_0 = None # Use a local variable for calculation result
        if maliyet is not None and total_allocated_lots is not None and total_cc_eft_fees is not None:
            if maliyet > 0 and total_allocated_lots >= 0:
                potential_buy_commission_at_maliyet = maliyet * total_allocated_lots * 0.002
                calculated_net_profit_at_taban_0 = -total_cc_eft_fees - potential_buy_commission_at_maliyet

        # Assign the calculated value to the main variable
        net_profit_at_taban_0 = calculated_net_profit_at_taban_0

        print(f"-> Halka Arz Fiyatı (0. Taban): {current_price_taban:.2f} TL")
        # YENİ: 0-Taban net kar/zarar yazdırma mantığı güncellendi
        if net_profit_at_taban_0 is not None:
            if net_profit_at_taban_0 >= 0:
                 print(f"   (NET KAR: +{net_profit_at_taban_0:.2f} TL)")
            else:
                 print(f"   (NET ZARAR: {net_profit_at_taban_0:.2f} TL)")
        else: # Eğer hesaplanamadıysa
             print("   (NET K/Z: Hesaplama bilgileri eksik/geçersiz)")


        # Projeksiyon için gerekli diğer bilgiler belli mi?
        # Toplam lot > 0 olmalı, maliyet > 0 olmalı, toplam CC+EFT giderleri belli olmalı.
        if total_allocated_lots is not None and total_allocated_lots > 0 and maliyet is not None and maliyet > 0 and total_cc_eft_fees is not None:
            current_price_taban_step = halka_arz_fiyati # Adım adım düşecek fiyatı takip etmek için yeni değişken

            for i in range(1, 11): # 1. tabandan 10. tabana kadar
                # Calculate price after i tabans
                current_price_taban_step *= 0.90 # %10 düşüş
                # Fiyat 0'ın altına düşemez
                current_price_taban_step_floored = max(0, current_price_taban_step)


                # Bu taban noktasındaki potansiyel brüt karı hesapla
                potential_brut_profit_at_taban_i = (current_price_taban_step_floored - maliyet) * total_allocated_lots

                # YENİ: Bu taban noktasındaki potansiyel borsa komisyonunu hesapla (Alış + Satış)
                potential_buy_commission_at_maliyet = maliyet * total_allocated_lots * 0.002
                potential_sell_commission_at_price = current_price_taban_step_floored * total_allocated_lots * 0.002
                potential_commission_at_price = potential_buy_commission_at_maliyet + potential_sell_commission_at_price


                # YENİ: Bu taban noktasındaki potansiyel net karı hesapla (Brüt Kar - CC+EFT Giderleri - Potansiyel Komisyon)
                potential_net_profit_at_taban_i = potential_brut_profit_at_taban_i - total_cc_eft_fees - potential_commission_at_price


                # Sonucu yazdır
                if potential_net_profit_at_taban_i >= 0:
                    print(f"-> {i}. Taban Sonrası Potansiyel Fiyat: {current_price_taban_step_floored:.2f} TL   (NET KAR: +{potential_net_profit_at_taban_i:.2f} TL)")
                else:
                    print(f"-> {i}. Taban Sonrası Potansiyel Fiyat: {current_price_taban_step_floored:.2f} TL   (NET ZARAR: {potential_net_profit_at_taban_i:.2f} TL)")

            # 10. tabandaki final potansiyel değerleri al
            projected_price_10_taban = current_price_taban_step_floored
            potential_net_profit_10_taban = potential_net_profit_at_taban_i # Son hesaplanan net kar


        else:
            print("-> Projeksiyon hesaplamaları için gerekli bilgiler (Toplam Lot > 0, Maliyet > 0, Toplam CC+EFT Giderleri) eksik/geçersiz.")
            projected_price_10_taban = None
            potential_net_profit_10_taban = None

    else:
        projected_price_10_taban = None
        potential_net_profit_10_taban = None
        print("-> 10 taban fiyat projeksiyonu yapılamadı (Halka Arz Fiyatı eksik/geçersiz).")

    print("-" * 60)


    # --- Tarih Farkı Hesaplama ---
    days_since_ipo = None # Başlangıçta None
    ipo_date_obj = None # Parse edilmiş tarih objesi

    print("\n### Tarih Analizi ###")
    if halka_arz_tarihi_str is not None and halka_arz_tarihi_str != "Belirtilmedi":
        try:
            # GG.AA.YYYY formatını kullanarak parse et
            ipo_date_obj = datetime.datetime.strptime(halka_arz_tarihi_str, "%d.%m.%Y").date()
            current_date = datetime.date.today() # Bugünün tarihini al

            date_difference = current_date - ipo_date_obj
            days_since_ipo = date_difference.days # Farkı gün olarak al

            print(f"-> Bugün ({current_date.strftime('%d.%m.%Y')}) ile Halka Arz Tarihi ({halka_arz_tarihi_str}) arasındaki fark: {days_since_ipo} gün.")

        except ValueError:
            print(f"-> Halka arz tarihi '{halka_arz_tarihi_str}' formatı (GG.AA.YYYY) uygun değil veya geçersiz bir tarih.")
            print("-> Tarih farkı hesaplanamadı.")

    else:
        print("-> Halka arz tarihi belirtilmediği için tarih farkı hesaplanamadı.")

    print("-" * 60)


    # --- Detaylı Özet ---
    print("\n### Halka Arz ve Yatırım Özeti ###")
    print("=" * 70) # Ayırıcı çizgi

    # Genel Bilgiler
    print(f"{'Halka Arz Adı':<35} : {halka_arz_adi}") # Hizalama genişletildi
    print(f"{'Halka Arz Tarihi':<35} : {halka_arz_tarihi_str}")
    print(f"{'Liste Tarihi':<35} : {satis_liste_tarihi_str}")
    # Tarih farkını özete ekle
    if days_since_ipo is not None:
        print(f"{'Halka Arzdan Bu Yana Geçen Gün':<35} : {days_since_ipo} gün")
    else:
        print(f"{'Halka Arzdan Bu Yana Geçen Gün':<35} : Hesaplamadı (Tarih hatası)")

    print(f"{'Toplam Hesap Sayısı':<35} : {toplam_hesap_sayisi if toplam_hesap_sayisi is not None else 'Belirtilmedi'}")
    print(f"{'Tanımlanan Hesaplar':<35} : {', '.join(account_list) if account_list else 'Tanımlanmadı'}")
    print(f"{'Halka Arz Fiyatı (Maliyet)':<35} : {f'{maliyet:.2f} TL' if maliyet is not None else 'Geçersiz/Alınamadı'}")
    print(f"{'Kredi Kartı Kullanımı':<35} : {kredi_karti_kullanildi_mi if kredi_karti_kullanildi_mi else 'Belirtilmedi'}")
    if kredi_karti_kullanildi_mi == "Evet" and kredi_karti_tutari is not None:
        print(f"{'Kredi Kartı Çekim Tutari':<35} : {f'{kredi_karti_tutari:.2f} TL'}")
    print(f"{'İade Yapıldı mı?':<35} : {iade_yapildi if iade_yapildi else 'Belirtilmedi'}")
    # Toplam İade Miktarını burada göster - YENİ YERİ BURADA VE SADECE BURADA
    if iade_yapildi == "Evet":
        print(f"{'Toplam İade Miktarı':<35} : {f'{total_refund:.2f} TL' if total_refund is not None else 'Hesaplanamadı (Genel iade evet dendi)'}")
    elif iade_yapildi == "Hayır":
        print(f"{'Toplam İade Miktarı':<35} : Yapılmadı")
    else: # Belirtilmedi veya Geçersiz Giriş
        print(f"{'Toplam İade Miktarı':<35} : Bilgi Yok")

    print(f"{'Alış Menüsü':<35} : {alis_menusu if alis_menusu else 'Belirtilmedi'}")
    print(f"{'Anlık Hisse Fiyatı (Şu An)':<35} : {f'{anlik_fiyat:.2f} TL' if anlik_fiyat is not None else 'Geçersiz/Alınamadı'}")
    print(f"{'Toplam Tahsis Edilen Lot':<35} : {total_allocated_lots if total_allocated_lots is not None else 'Hesaplanamadı'}")
    print("-" * 60)

    # Giderler Özeti
    print("\nGiderler Özeti:")
    print("-" * 60)
    # Gider kalemlerinden en az biri hesaplandıysa veya toplam belli ise göster
    if cc_fee is not None or (toplam_hesap_sayisi is not None and toplam_hesap_sayisi > 0) or total_commission is not None or total_expenses is not None:
        print(f"{'Kredi Kartı Komisyon Gideri':<35} : {f'{cc_fee:.2f} TL' if cc_fee is not None else 'Hesaplanamadı'}")
        # EFT ücreti hesap sayısı geçerli ise her zaman hesaplanır (0 veya >0) ve iadeye göre güncellenir
        eft_label = 'Toplam EFT/Transfer Gideri (Tek Yön)'
        if iade_yapildi == "Evet" and toplam_hesap_sayisi is not None and toplam_hesap_sayisi > 0:
            eft_label = 'Toplam EFT/Transfer Gideri (Çift Yön)' # Etiket iade durumuna göre değişir
        print(f"{eft_label:<35} : {f'{eft_fee:.2f} TL' if toplam_hesap_sayisi is not None and toplam_hesap_sayisi > 0 else 'Hesaplanamadı'}")

        print(f"{'Toplam Borsa Komisyonu':<35} : {f'{total_commission:.2f} TL' if total_commission is not None else 'Hesaplanamadı'}")
        print(f"{'TOPLAM GİDERLER':<35} : {f'{total_expenses:.2f} TL' if total_expenses is not None else 'Hesaplanamadı'}") # TOPLAM GİDERLERİ VURGULA
    else:
        print("Gider bilgileri girilmedi veya hesaplanamadı.")
    print("-" * 60)

    # Hesap Bazında Detaylar (Sadece hesap listesi dolu ise)
    if account_list:
        print("\nHesap Bazında Gerçekleşen/Güncel Tahsisat, Durum ve Kar/Zarar:")
        # Başlıkları hizalamak için maksimum hesap adı uzunluğunu bul
        max_acc_name_len = max(len(acc) for acc in account_list) if account_list else 10 # Minimum genişlik

        # Sütun başlıkları güncellendi ve genişletildi
        # 'Yatırılan (TL)' sütunu önceki istekle eklenmişti, buraya dahil edildi
        header_format = f"{'Hesap Adı':<{max_acc_name_len}} | {'Lot':>6} | {'Yatırılan (TL)':>16} | {'Maliyet (TL)':>13} | {'Satış Durumu':<16} | {'Kull. Fiyat (TL)':>16} | {'Brüt K/Z (TL)':>16} | {'Komisyon (TL)':>14} | {'Gider Payı (Tahmini)':>20} | {'NET K/Z (TL)':>16}"
        # Çizgi uzunluğunu header_format uzunluğuna göre ayarla
        print("-" * len(header_format))
        print(header_format)
        print("-" * len(header_format))

        # Her hesap için değerleri yazdır
        for account_name in account_list:
            # Get ile None gelme ihtimalini yönetiyoruz
            lot = lots_per_account.get(account_name)
            amount_transferred = amount_transferred_per_account.get(account_name) # Yatırılan parayı al
            sale_status = sale_status_per_account.get(account_name, "Bilgi Yok")
            price_used = price_used_for_pl_per_account.get(account_name)
            acc_brut_realized_pl = profit_loss_per_account_brut.get(account_name)
            acc_commission = commission_per_account.get(account_name) # Hesabın komisyonunu al
            acc_refund = refund_per_account.get(account_name) # Hesabın iadesini al


            # Hesap Bazında Gider Payı Tahmini (Toplam Lot içindeki orana göre)
            gider_payi_tahmini = None
            # Toplam lot > 0 olmalı ve toplam giderler hesaplanmış olmalı
            # Dikkat: Burada kullanılan total_expenses, Borsa Komisyonunu da içeriyor artık.
            if total_allocated_lots is not None and total_allocated_lots > 0 and total_expenses is not None:
                # Eğer bu hesapta lot varsa, orantısal payını hesapla
                if lot is not None and lot > 0:
                    oran = lot / total_allocated_lots
                    # Gider payı hesaplanırken kendi komisyonu hariç tutulabilir mi?
                    # Hayır, Toplam Giderler içindeki orantısal payı almak daha basit ve tutarlı.
                    gider_payi_tahmini = total_expenses * oran
                elif lot is not None and lot == 0: # Lot 0 ise gider payı 0
                    gider_payi_tahmini = 0.0
            # else: gider_payi_tahmini None kalır


            # Hesap bazında net kar/zarar (Brüt kar/zarar ve gider payı belli ise)
            # Hesap bazında net kar/zarar = Brüt Kar/Zarar - Hesabın TOPLAM Gider Payı (Orantısal)
            acc_net_realized_pl = None
            if acc_brut_realized_pl is not None and gider_payi_tahmini is not None:
                acc_net_realized_pl = acc_brut_realized_pl - gider_payi_tahmini
            # else: acc_net_realized_pl None kalır.


            # Yazdırılacak değerleri formatla (Genişletilmiş sütun genişliklerine göre ayarlandı)
            lot_str = str(lot) if lot is not None else 'N/A'
            amount_transferred_str = f"{amount_transferred:.2f}" if amount_transferred is not None else 'N/A' # Yatırılan para stringi
            maliyet_str = f"{maliyet:.2f}" if maliyet is not None else 'N/A'
            # Satış fiyatı girildiyse onu, satılmadıysa anlık fiyatı gösterelim bu sütunda (Kull. Fiyat)
            kull_fiyat_str = f"{price_used:.2f}" if price_used is not None else 'N/A'


            brut_pl_str = "Hesaplanamadı"
            if acc_brut_realized_pl is not None:
                brut_pl_str = f"+{acc_brut_realized_pl:.2f}" if acc_brut_realized_pl >= 0 else f"{acc_brut_realized_pl:.2f}"

            acc_commission_str = "Hesaplanamadı" if acc_commission is None else f"{acc_commission:.2f}"

            gider_payi_str = "Hesaplanamadı" if gider_payi_tahmini is None else f"{gider_payi_tahmini:.2f}"


            net_pl_str = "Hesaplanamadı"
            if acc_net_realized_pl is not None:
                net_pl_str = f"+{acc_net_realized_pl:.2f}" if acc_net_realized_pl >= 0 else f"{acc_net_realized_pl:.2f}"
            elif acc_brut_realized_pl is not None and gider_payi_tahmini is not None:
                 pass # Should not happen with current logic, but keep for robustness
            elif lot is not None and lot == 0: # Lot 0 ise net kar/zarar 0'dır.
                net_pl_str = "0.00"
            elif acc_brut_realized_pl is None and (lot is not None and lot > 0): # Added clarification for why net might not be calculated
                 net_pl_str = "[Brüt Hsp. Yok]"


            # row_format genişletilmiş sütun genişliklerine göre ayarlandı
            row_format = f"{account_name:<{max_acc_name_len}} | {lot_str:>6} | {amount_transferred_str:>16} | {maliyet_str:>13} | {sale_status:<16} | {kull_fiyat_str:>16} | {brut_pl_str:>16} | {acc_commission_str:>14} | {gider_payi_str:>20} | {net_pl_str:>16}"
            print(row_format)

        print("-" * len(header_format))


    # Genel Toplam Hesaplama Sonuçları (Gerçekleşen/Güncel)
    print("\nGenel Toplamlar (Gerçekleşen/Güncel):")
    print("-" * 60)
    print(f"{'Toplam Tahsis Edilen Lot':<35} : {total_allocated_lots if total_allocated_lots is not None else 'Hesaplanamadı'}")

    # YENİ: Toplam Yatırılan Para
    if total_amount_transferred is not None:
         print(f"{'TOPLAM YATIRILAN PARA':<35} : {f'{total_amount_transferred:.2f} TL'}")
    else:
         print(f"{'TOPLAM YATIRILAN PARA':<35} : Hesaplamadı")


    print(f"{'Toplam Maliyet':<35} : {f'{total_cost:.2f} TL' if total_cost is not None else 'Hesaplanamadı'}")

    # Toplam İade Miktarını burada göster - YENİ YERİ BURADA VE SADECE BURADA
    if iade_yapildi == "Evet":
        print(f"{'Toplam İade Miktarı':<35} : {f'{total_refund:.2f} TL' if total_refund is not None else 'Hesaplanamadı (Genel iade evet dendi)'}")
    elif iade_yapildi == "Hayır":
        print(f"{'Toplam İade Miktarı':<35} : Yapılmadı")
    else: # Belirtilmedi veya Geçersiz Giriş
        print(f"{'Toplam İade Miktarı':<35} : Bilgi Yok")

    # Toplam Giderler kalemlerini ve toplamı yazdır
    print(f"{'Kredi Kartı Komisyon Gideri':<35} : {f'{cc_fee:.2f} TL' if cc_fee is not None else 'Hesaplanamadı'}")
    # EFT ücreti hesap sayısı geçerli ise her zaman hesaplanır (0 veya >0)
    eft_label_total = 'Toplam EFT/Transfer Gideri' # Etiket iade durumuna göre değişmez, çünkü toplam gider bu kalemi içeriyor
    print(f"{eft_label_total:<35} : {f'{eft_fee:.2f} TL' if toplam_hesap_sayisi is not None and toplam_hesap_sayisi > 0 else 'Hesaplanamadı'}")

    print(f"{'Toplam Borsa Komisyonu':<35} : {f'{total_commission:.2f} TL' if total_commission is not None else 'Hesaplanamadı'}")
    print(f"{'TOPLAM GİDERLER':<35} : {f'{total_expenses:.2f} TL' if total_expenses is not None else 'Hesaplanamadı'}") # TOPLAM GİDERLERİ VURGULA


    # Toplam Gerçekleşen/Güncel NET Kar/Zararı yazdır
    if total_realized_net_profit is not None:
        net_realized_label = "TOPLAM NET KAR (Gerçekleşen/Güncel)" if total_realized_net_profit >= 0 else "TOPLAM NET ZARAR (Gerçekleşen/Güncel)"
        net_realized_value_str = f"+{total_realized_net_profit:.2f} TL" if total_realized_net_profit >= 0 else f"{total_realized_net_profit:.2f} TL"
        print(f"{net_realized_label:<35} : {net_realized_value_str}") # TOPLAM NET K/Z VURGULA
    elif total_realized_brut_profit is not None and total_expenses is None:
        print(f"{'TOPLAM NET K/Z (Gerçekleşen/Güncel)':<35} : Gider bilgileri eksik, net hesaplanamadı.")
    elif total_realized_brut_profit is None:
        print(f"{'TOPLAM NET K/Z (Gerçekleşen/Güncel)':<35} : Hesaplamadı")

    # YENİ: Toplam Net Kar Yüzdesini yazdır
    if net_profit_percentage is not None:
        net_percentage_label = "TOPLAM YÜZDESEL NET KAR" if net_profit_percentage >= 0 else "TOPLAM YÜZDESEL NET ZARAR"
        net_percentage_value_str = f"+%{net_profit_percentage:.2f}" if net_profit_percentage >= 0 else f"%{net_profit_percentage:.2f}"
        print(f"{net_percentage_label:<35} : {net_percentage_value_str}")
    # Hesaplanamama durumları yukarıda belirtildiği için burada ayrıca belirtmeye gerek yok.

    print("=" * 70) # Ayırıcı çizgi


    # Güle güle mesajı
    print("\n### Analiz Tamamlandı. ###")
    print("### İyi Günler! ###")


# Botu çalıştırmak için ana fonksiyonu çağırıyoruz
if __name__ == "__main__":
    halka_arz_tam_analiz_v8()