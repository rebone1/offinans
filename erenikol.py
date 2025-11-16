from telethon import TelegramClient, events
import asyncio
import tkinter as tk
from tkinter import ttk
from tkinter.scrolledtext import ScrolledText
from PIL import Image, ImageTk
import io
import threading
import re

# Telegram API bilgileri
api_id = 25840424
api_hash = "40402c70e16159b6573a99f9f29ff396"
telefon_numarasi = "+905050197665"

# Kanalları kategorilere ayır
ana_kanallar = [
    -1002073299436, -1001794244591, -1002253198765, -1001464733616,
    -1001132675932, -1002715823681, -1001408497241, -1001416537278,
    -1002661918029, -1001388938663, -1002362933198, -1001241450764,
    -1001492827174, 983553933,-1001555157175,-1002023987764,-1002060048266,
    -1002653416210,-1002139000968
]

# Yeni ID'ler eklendi
ozel_kanallar = [-1002608963122, -1002430032429, -1002239803581, -1002883471894, -1002426639373, -1002570549705]

ozel_kanal2 = [-1002635200698]

# Tüm kanallar
tum_kanallar = ana_kanallar + ozel_kanallar + ozel_kanal2

client = TelegramClient("kanal_takip", api_id, api_hash)

# Tkinter ana pencere
root = tk.Tk()
root.title("Telegram Kanal Takip - 3 Panel")
root.geometry("1600x750")
root.configure(bg='#f0f0f0')

# Ana frame
main_frame = tk.Frame(root, bg='#f0f0f0')
main_frame.pack(fill='both', expand=True, padx=10, pady=10)

# Sol panel (Ana Kanallar)
sol_frame = tk.LabelFrame(main_frame, text=f"Ana Kanallar ({len(ana_kanallar)} kanal)", 
                         font=('Arial', 12, 'bold'), bg='#e8f4fd', fg='#2c5aa0')
sol_frame.pack(side='left', fill='both', expand=True, padx=(0, 3))

# Sol panel içerik
sol_text_area = ScrolledText(sol_frame, wrap=tk.WORD, font=("Arial", 10), 
                            bg='white', fg='black', height=22)
sol_text_area.pack(fill='both', expand=True, padx=10, pady=10)

# Sol panel için görüntü label
sol_image_label = tk.Label(sol_frame, bg='#e8f4fd')
sol_image_label.pack(pady=5)

# Orta panel (Özel Kanallar)
orta_frame = tk.LabelFrame(main_frame, text=f"Özel Kanal ({len(ozel_kanallar)} kanal)", 
                          font=('Arial', 12, 'bold'), bg='#fff2e8', fg='#cc5500')
orta_frame.pack(side='left', fill='both', expand=True, padx=(3, 3))

# Orta panel içerik
orta_text_area = ScrolledText(orta_frame, wrap=tk.WORD, font=("Arial", 10), 
                             bg='white', fg='black', height=22)
orta_text_area.pack(fill='both', expand=True, padx=10, pady=10)

# Orta panel için görüntü label
orta_image_label = tk.Label(orta_frame, bg='#fff2e8')
orta_image_label.pack(pady=5)

# Sağ panel (Özel Kanal 2)
sag_frame = tk.LabelFrame(main_frame, text=f"Özel Kanal 2 ({len(ozel_kanal2)} kanal)", 
                         font=('Arial', 12, 'bold'), bg='#e8f8e8', fg='#006600')
sag_frame.pack(side='right', fill='both', expand=True, padx=(3, 0))

# Sağ panel içerik
sag_text_area = ScrolledText(sag_frame, wrap=tk.WORD, font=("Arial", 10), 
                            bg='white', fg='black', height=22)
sag_text_area.pack(fill='both', expand=True, padx=10, pady=10)

# Sağ panel için görüntü label
sag_image_label = tk.Label(sag_frame, bg='#e8f8e8')
sag_image_label.pack(pady=5)

# Alt panel (Durum bilgisi)
alt_frame = tk.Frame(root, bg='#f0f0f0')
alt_frame.pack(fill='x', padx=10, pady=(0, 10))

# Arama paneli
arama_frame = tk.LabelFrame(alt_frame, text="Arama", font=('Arial', 10, 'bold'), bg='#f8f8f8')
arama_frame.pack(fill='x', pady=(0, 5))

# Arama kutusu ve butonları
arama_ust_frame = tk.Frame(arama_frame, bg='#f8f8f8')
arama_ust_frame.pack(fill='x', padx=10, pady=5)

# Arama kutusu
tk.Label(arama_ust_frame, text="Ara:", bg='#f8f8f8', font=('Arial', 9)).pack(side='left')
arama_entry = tk.Entry(arama_ust_frame, font=('Arial', 10), width=30)
arama_entry.pack(side='left', padx=(5, 10))

# Arama butonları
arama_ana_btn = tk.Button(arama_ust_frame, text="Ana'da Ara", command=lambda: ara_metinde("ana"),
                         bg='#e8f4fd', fg='#2c5aa0', font=('Arial', 9))
arama_ana_btn.pack(side='left', padx=(0, 5))

arama_ozel_btn = tk.Button(arama_ust_frame, text="Özel'de Ara", command=lambda: ara_metinde("ozel"),
                          bg='#fff2e8', fg='#cc5500', font=('Arial', 9))
arama_ozel_btn.pack(side='left', padx=(0, 5))

arama_ozel2_btn = tk.Button(arama_ust_frame, text="Özel2'de Ara", command=lambda: ara_metinde("ozel2"),
                           bg='#e8f8e8', fg='#006600', font=('Arial', 9))
arama_ozel2_btn.pack(side='left', padx=(0, 5))

arama_tum_btn = tk.Button(arama_ust_frame, text="Tümünde Ara", command=lambda: ara_metinde("tum"),
                         bg='#ffe6f0', fg='#800040', font=('Arial', 9))
arama_tum_btn.pack(side='left', padx=(0, 10))

# Temizle butonları
temizle_arama_btn = tk.Button(arama_ust_frame, text="Aramayı Temizle", command=lambda: arama_temizle(),
                             bg='#f0f0f0', fg='#666666', font=('Arial', 9))
temizle_arama_btn.pack(side='left')

# Arama sonucu bilgisi
arama_sonuc_label = tk.Label(arama_frame, text="", bg='#f8f8f8', font=('Arial', 9))
arama_sonuc_label.pack(pady=(0, 5))

# Durum çubuğu
status_frame = tk.Frame(alt_frame, bg='#f0f0f0')
status_frame.pack(fill='x')

status_label = tk.Label(status_frame, text="Telegram'a bağlanılıyor...", 
                       fg="orange", bg='#f0f0f0', font=('Arial', 10))
status_label.pack(side='left')

# İstatistik labels
ana_mesaj_sayisi = tk.Label(status_frame, text="Ana: 0 mesaj", 
                           fg="#2c5aa0", bg='#f0f0f0', font=('Arial', 9))
ana_mesaj_sayisi.pack(side='right', padx=(10, 0))

ozel_mesaj_sayisi = tk.Label(status_frame, text="Özel: 0 mesaj", 
                            fg="#cc5500", bg='#f0f0f0', font=('Arial', 9))
ozel_mesaj_sayisi.pack(side='right', padx=(10, 0))

ozel2_mesaj_sayisi = tk.Label(status_frame, text="Özel2: 0 mesaj", 
                             fg="#006600", bg='#f0f0f0', font=('Arial', 9))
ozel2_mesaj_sayisi.pack(side='right', padx=(10, 0))

# Mesaj sayacları
ana_sayac = 0
ozel_sayac = 0
ozel2_sayac = 0

# Görsel zamanlayıcıları için değişkenler
image_timers = {}

# Arama fonksiyonları
def ara_metinde(panel):
    """Belirtilen panelde arama yapar"""
    arama_metni = arama_entry.get().strip()
    if not arama_metni:
        arama_sonuc_label.config(text="⚠️ Arama metni giriniz!", fg='red')
        return
    
    # Önceki aramaları temizle
    arama_temizle()
    
    bulunan_sayisi = 0
    toplam_sayac = 0
    
    if panel == "ana" or panel == "tum":
        bulunan_sayisi += ara_ve_isaretle(sol_text_area, arama_metni)
        toplam_sayac += 1
    
    if panel == "ozel" or panel == "tum":
        bulunan_sayisi += ara_ve_isaretle(orta_text_area, arama_metni)
        toplam_sayac += 1
        
    if panel == "ozel2" or panel == "tum":
        bulunan_sayisi += ara_ve_isaretle(sag_text_area, arama_metni)
        toplam_sayac += 1
    
    # Sonucu göster
    if bulunan_sayisi > 0:
        panel_adi = {"ana": "Ana panelde", "ozel": "Özel panelde", "ozel2": "Özel2 panelde", "tum": "Tüm panellerde"}
        arama_sonuc_label.config(text=f"✅ '{arama_metni}' için {panel_adi[panel]} {bulunan_sayisi} sonuç bulundu", fg='green')
    else:
        arama_sonuc_label.config(text=f"❌ '{arama_metni}' bulunamadı", fg='red')

def ara_ve_isaretle(text_widget, arama_metni):
    """Text widget'ında arama yapar ve bulunan yerleri sarı ile işaretler"""
    # Büyük-küçük harf duyarsız arama
    icerik = text_widget.get("1.0", tk.END)
    bulunan_sayisi = 0
    
    # Tag yapılandırması
    text_widget.tag_configure("arama_highlight", background="yellow", foreground="black")
    
    # Arama kelimesinin tüm örneklerini bul
    start_index = "1.0"
    while True:
        start_index = text_widget.search(arama_metni, start_index, tk.END, nocase=True)
        if not start_index:
            break
            
        # Bulunan kelimeyi işaretle
        end_index = f"{start_index}+{len(arama_metni)}c"
        text_widget.tag_add("arama_highlight", start_index, end_index)
        bulunan_sayisi += 1
        
        # Sonraki aramaya devam et
        start_index = end_index
    
    # İlk bulunan yere git
    if bulunan_sayisi > 0:
        first_match = text_widget.search(arama_metni, "1.0", tk.END, nocase=True)
        if first_match:
            text_widget.see(first_match)
    
    return bulunan_sayisi

def arama_temizle():
    """Arama işaretlerini temizler"""
    sol_text_area.tag_delete("arama_highlight")
    orta_text_area.tag_delete("arama_highlight")
    sag_text_area.tag_delete("arama_highlight")
    arama_sonuc_label.config(text="")

# Enter tuşu ile arama
def on_enter_key(event):
    ara_metinde("tum")

arama_entry.bind('<Return>', on_enter_key)

def clear_image_after_delay(image_label, panel_name):
    """10 saniye sonra görseli temizle"""
    def clear_image():
        image_label.config(image='')
        image_label.image = None
        if panel_name in image_timers:
            del image_timers[panel_name]
    
    # Varolan timer'ı iptal et
    if panel_name in image_timers:
        root.after_cancel(image_timers[panel_name])
    
    # Yeni timer ayarla (10 saniye = 10000 milisaniye)
    timer_id = root.after(10000, clear_image)
    image_timers[panel_name] = timer_id

def gui_insert_message(kanal_id, message_text, image_data=None):
    """GUI'ye mesaj ekleme fonksiyonu - kanalın türüne göre paneli seç"""
    global ana_sayac, ozel_sayac, ozel2_sayac
    
    try:
        if kanal_id in ozel_kanal2:
            # Özel Kanal 2'ye sağ panele ekle
            text_area = sag_text_area
            image_label = sag_image_label
            panel_name = "sag"
            ozel2_sayac += 1
            ozel2_mesaj_sayisi.config(text=f"Özel2: {ozel2_sayac} mesaj")
        elif kanal_id in ozel_kanallar:
            # Özel kanallara orta panele ekle
            text_area = orta_text_area
            image_label = orta_image_label
            panel_name = "orta"
            ozel_sayac += 1
            ozel_mesaj_sayisi.config(text=f"Özel: {ozel_sayac} mesaj")
        else:
            # Ana kanallara sol panele ekle
            text_area = sol_text_area
            image_label = sol_image_label
            panel_name = "sol"
            ana_sayac += 1
            ana_mesaj_sayisi.config(text=f"Ana: {ana_sayac} mesaj")
        
        # Mesajı ekle
        text_area.insert(tk.END, message_text + "\n" + "="*50 + "\n\n")
        text_area.see(tk.END)
        
        # Görüntü varsa ekle (en büyük boyutta, sınır yok)
        if image_data:
            image = Image.open(io.BytesIO(image_data))
            
            # Görüntüyü panel genişliğine göre boyutlandır (maksimum boyut)
            # Panel genişliği yaklaşık 500 pixel, yükseklik sınırı yok
            panel_width = 480  # Biraz margin bırak
            original_width, original_height = image.size
            
            # Genişlik oranına göre yeniden boyutlandır
            if original_width > panel_width:
                ratio = panel_width / original_width
                new_height = int(original_height * ratio)
                image = image.resize((panel_width, new_height), Image.Resampling.LANCZOS)
            
            img_tk = ImageTk.PhotoImage(image)
            image_label.config(image=img_tk)
            image_label.image = img_tk
            
            # 10 saniye sonra görseli temizle
            clear_image_after_delay(image_label, panel_name)
            
    except Exception as e:
        print(f"GUI güncelleme hatası: {e}")

# Mesaj dinleyici
@client.on(events.NewMessage(chats=tum_kanallar))
async def handler(event):
    """Yeni mesaj geldiğinde çalışacak fonksiyon"""
    try:
        # Kanal bilgilerini al
        chat_title = "Bilinmeyen Kanal"
        kanal_id = event.chat_id
        
        if hasattr(event.chat, 'title') and event.chat.title:
            chat_title = event.chat.title
        
        # Mesaj metni
        message_text = event.message.message or "[Medya mesajı]"
        
        # Zaman damgası ekle
        from datetime import datetime
        zaman = datetime.now().strftime("%H:%M:%S")
        
        # Kanal türü belirle
        if kanal_id in ozel_kanal2:
            kanal_turu = "🟢 ÖZEL2"
        elif kanal_id in ozel_kanallar:
            kanal_turu = "🔸 ÖZEL"
        else:
            kanal_turu = "🔹 ANA"
        
        formatted_msg = f"{kanal_turu} [{zaman}] {chat_title}\n{message_text}"
        
        # Medya varsa indir
        if event.message.media:
            try:
                # Sadece fotoğraf ve küçük dosyaları indir
                if hasattr(event.message.media, 'photo') or (
                    hasattr(event.message.media, 'document') and 
                    event.message.media.document.size < 5 * 1024 * 1024
                ):
                    data = await event.message.download_media(bytes)
                    root.after(0, gui_insert_message, kanal_id, formatted_msg, data)
                else:
                    root.after(0, gui_insert_message, kanal_id, formatted_msg)
            except Exception as e:
                print(f"Medya indirme hatası: {e}")
                root.after(0, gui_insert_message, kanal_id, formatted_msg)
        else:
            root.after(0, gui_insert_message, kanal_id, formatted_msg)
            
    except Exception as e:
        print(f"Mesaj işleme hatası: {e}")

# Telegram client'ı çalıştıran async fonksiyon
async def telegram_main():
    """Telegram client'ı başlatır ve çalıştırır"""
    try:
        await client.start(phone=telefon_numarasi)
        print("Telegram bağlantısı başarılı.")
        print(f"Toplam {len(tum_kanallar)} kanal takip ediliyor...")
        
        print("\nAna Kanallar:")
        for kanal_id in ana_kanallar:
            try:
                entity = await client.get_entity(kanal_id)
                print(f"- {entity.title}")
            except:
                print(f"- Kanal ID: {kanal_id} (erişim sorunu)")
        
        print("\nÖzel Kanallar:")
        for kanal_id in ozel_kanallar:
            try:
                entity = await client.get_entity(kanal_id)
                print(f"- {entity.title}")
            except:
                print(f"- Kanal ID: {kanal_id} (erişim sorunu)")
        
        print("\nÖzel Kanal 2:")
        for kanal_id in ozel_kanal2:
            try:
                entity = await client.get_entity(kanal_id)
                print(f"- {entity.title}")
            except:
                print(f"- Kanal ID: {kanal_id} (erişim sorunu)")
        
        await client.run_until_disconnected()
    except Exception as e:
        print(f"Telegram bağlantı hatası: {e}")
    finally:
        print("Telegram bağlantısı kapandı.")

def run_telegram():
    """Telegram client'ı ayrı thread'de çalıştırır"""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        loop.run_until_complete(telegram_main())
    finally:
        loop.close()

def on_closing():
    """Uygulama kapanırken çalışacak fonksiyon"""
    print("Uygulama kapatılıyor...")
    
    # Tüm timer'ları iptal et
    for timer_id in image_timers.values():
        root.after_cancel(timer_id)
    
    if client.is_connected():
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(client.disconnect())
        loop.close()
    root.destroy()

def update_status():
    """Bağlantı durumunu günceller"""
    if client.is_connected():
        status_label.config(text="✅ Telegram'a bağlı - Mesajlar izleniyor", fg="green")
    else:
        status_label.config(text="🔄 Telegram'a bağlanılıyor...", fg="orange")
    root.after(5000, update_status)

def temizle_ana():
    """Ana panel mesajlarını temizle"""
    sol_text_area.delete(1.0, tk.END)
    global ana_sayac
    ana_sayac = 0
    ana_mesaj_sayisi.config(text="Ana: 0 mesaj")

def temizle_ozel():
    """Özel panel mesajlarını temizle"""
    orta_text_area.delete(1.0, tk.END)
    global ozel_sayac
    ozel_sayac = 0
    ozel_mesaj_sayisi.config(text="Özel: 0 mesaj")

def temizle_ozel2():
    """Özel 2 panel mesajlarını temizle"""
    sag_text_area.delete(1.0, tk.END)
    global ozel2_sayac
    ozel2_sayac = 0
    ozel2_mesaj_sayisi.config(text="Özel2: 0 mesaj")

def temizle_gorsel_ana():
    """Ana panel görselini temizle"""
    sol_image_label.config(image='')
    sol_image_label.image = None
    if "sol" in image_timers:
        root.after_cancel(image_timers["sol"])
        del image_timers["sol"]

def temizle_gorsel_ozel():
    """Özel panel görselini temizle"""
    orta_image_label.config(image='')
    orta_image_label.image = None
    if "orta" in image_timers:
        root.after_cancel(image_timers["orta"])
        del image_timers["orta"]

def temizle_gorsel_ozel2():
    """Özel 2 panel görselini temizle"""
    sag_image_label.config(image='')
    sag_image_label.image = None
    if "sag" in image_timers:
        root.after_cancel(image_timers["sag"])
        del image_timers["sag"]

# Temizleme butonları
buton_frame = tk.Frame(alt_frame, bg='#f0f0f0')
buton_frame.pack(fill='x', pady=(5, 0))

# Üst sıra butonları (Mesaj temizleme)
mesaj_buton_frame = tk.Frame(buton_frame, bg='#f0f0f0')
mesaj_buton_frame.pack(fill='x', pady=(0, 3))

temizle_ana_btn = tk.Button(mesaj_buton_frame, text="Ana Paneli Temizle", 
                           command=temizle_ana, bg='#e8f4fd', fg='#2c5aa0',
                           font=('Arial', 9))
temizle_ana_btn.pack(side='left', padx=(0, 5))

temizle_ozel_btn = tk.Button(mesaj_buton_frame, text="Özel Paneli Temizle", 
                            command=temizle_ozel, bg='#fff2e8', fg='#cc5500',
                            font=('Arial', 9))
temizle_ozel_btn.pack(side='left', padx=(0, 5))

temizle_ozel2_btn = tk.Button(mesaj_buton_frame, text="Özel2 Paneli Temizle", 
                             command=temizle_ozel2, bg='#e8f8e8', fg='#006600',
                             font=('Arial', 9))
temizle_ozel2_btn.pack(side='left')

# Alt sıra butonları (Görsel temizleme)
gorsel_buton_frame = tk.Frame(buton_frame, bg='#f0f0f0')
gorsel_buton_frame.pack(fill='x')

temizle_gorsel_ana_btn = tk.Button(gorsel_buton_frame, text="Ana Görseli Temizle", 
                                  command=temizle_gorsel_ana, bg='#d4e6f7', fg='#1e4d7b',
                                  font=('Arial', 9))
temizle_gorsel_ana_btn.pack(side='left', padx=(0, 5))

temizle_gorsel_ozel_btn = tk.Button(gorsel_buton_frame, text="Özel Görseli Temizle", 
                                   command=temizle_gorsel_ozel, bg='#f7e6d4', fg='#8b4000',
                                   font=('Arial', 9))
temizle_gorsel_ozel_btn.pack(side='left', padx=(0, 5))

temizle_gorsel_ozel2_btn = tk.Button(gorsel_buton_frame, text="Özel2 Görseli Temizle", 
                                    command=temizle_gorsel_ozel2, bg='#d4f7d4', fg='#004d00',
                                    font=('Arial', 9))
temizle_gorsel_ozel2_btn.pack(side='left')

# Kapanış protokolü
root.protocol("WM_DELETE_WINDOW", on_closing)

# Ana program
if __name__ == "__main__":
    # Telegram client'ı ayrı thread'de başlat
    telegram_thread = threading.Thread(target=run_telegram, daemon=True)
    telegram_thread.start()
    
    # Status güncellemesini başlat
    root.after(1000, update_status)
    
    # Tkinter GUI'yi ana thread'de çalıştır
    print("GUI başlatılıyor...")
    print("Sol panel: Ana kanallar")
    print("Orta panel: Özel kanallar")
    print("Sağ panel: Özel Kanal 2")
    print("Görseller maksimum boyutta açılacak ve 10 saniye sonra otomatik kaybolacak")
    print("Arama kutusu ile mesajlarda arama yapabilirsiniz")
    root.mainloop()