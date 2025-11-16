import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import webview
import threading
import time
import requests
from bs4 import BeautifulSoup
import json
import webbrowser
from datetime import datetime
import re

    # python "C:\Users\ermeyen\Desktop\ermisim\test\Python\aaaborsatakip.py"


class GelismisHisseAnalysPaneli:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🚀 Gelişmiş Hisse Senedi Analiz Paneli v2.0")
        self.root.geometry("1600x1000")
        self.root.configure(bg='#1a1a1a')
        
        # Tema renkleri
        self.colors = {
            'bg_dark': '#1a1a1a',
            'bg_medium': '#2d2d2d',
            'bg_light': '#404040',
            'accent_green': '#00ff88',
            'accent_blue': '#0088ff',
            'accent_red': '#ff4444',
            'accent_yellow': '#ffaa00',
            'text_white': '#ffffff',
            'text_gray': '#cccccc'
        }
        
        # Ana çerçeve
        self.main_frame = tk.Frame(self.root, bg=self.colors['bg_dark'])
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # Link takip listeleri
        self.haber_linkleri = []
        self.twitter_linkleri = []
        self.bulten_linkleri = []
        
        self.setup_ui()
        
    def setup_ui(self):
        # Başlık
        title_frame = tk.Frame(self.main_frame, bg=self.colors['bg_dark'])
        title_frame.pack(fill=tk.X, pady=(0, 15))
        
        title_label = tk.Label(title_frame, text="📈 HİSSE SENEDİ ANALİZ PANELİ", 
                              font=("Arial", 16, "bold"), fg=self.colors['accent_green'], 
                              bg=self.colors['bg_dark'])
        title_label.pack()
        
        # Üst kısım - Hisse kodu girişi (geliştirilmiş)
        top_frame = tk.LabelFrame(self.main_frame, text="🎯 Hisse Seçimi", 
                                 font=("Arial", 11, "bold"), fg=self.colors['text_white'], 
                                 bg=self.colors['bg_medium'], bd=2, relief=tk.GROOVE)
        top_frame.pack(fill=tk.X, pady=(0, 15))
        
        input_frame = tk.Frame(top_frame, bg=self.colors['bg_medium'])
        input_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Label(input_frame, text="Hisse Kodu:", font=("Arial", 12, "bold"), 
                fg=self.colors['text_white'], bg=self.colors['bg_medium']).pack(side=tk.LEFT, padx=(0, 8))
        
        self.hisse_entry = tk.Entry(input_frame, font=("Arial", 12, "bold"), width=12, 
                                   bg=self.colors['bg_light'], fg=self.colors['text_white'], 
                                   insertbackground=self.colors['accent_green'], bd=2, relief=tk.GROOVE)
        self.hisse_entry.pack(side=tk.LEFT, padx=(0, 15))
        self.hisse_entry.bind('<Return>', lambda e: self.analiz_baslat())
        
        # Butonlar çerçevesi
        buttons_frame = tk.Frame(input_frame, bg=self.colors['bg_medium'])
        buttons_frame.pack(side=tk.LEFT, padx=(0, 20))
        
        tk.Button(buttons_frame, text="🔍 ANALİZ BAŞLAT", font=("Arial", 11, "bold"),
                 bg=self.colors['accent_green'], fg='black', command=self.analiz_baslat,
                 relief=tk.FLAT, padx=25, pady=8, cursor='hand2').pack(side=tk.LEFT, padx=(0, 10))
        
        tk.Button(buttons_frame, text="🌐 TÜM SİTELERİ AÇ", font=("Arial", 10, "bold"),
                 bg=self.colors['accent_blue'], fg='white', command=self.tum_siteleri_ac,
                 relief=tk.FLAT, padx=20, pady=6, cursor='hand2').pack(side=tk.LEFT, padx=(0, 10))
        
        tk.Button(buttons_frame, text="🔄 YENİLE", font=("Arial", 10, "bold"),
                 bg=self.colors['accent_yellow'], fg='black', command=self.tum_panelleri_yenile,
                 relief=tk.FLAT, padx=15, pady=6, cursor='hand2').pack(side=tk.LEFT)
        
        # Durum etiketi (geliştirilmiş)
        status_frame = tk.Frame(input_frame, bg=self.colors['bg_medium'])
        status_frame.pack(side=tk.RIGHT)
        
        tk.Label(status_frame, text="📊 Durum:", font=("Arial", 10, "bold"),
                fg=self.colors['text_gray'], bg=self.colors['bg_medium']).pack(side=tk.LEFT)
        
        self.durum_label = tk.Label(status_frame, text="Hazır", font=("Arial", 11, "bold"),
                                   fg=self.colors['accent_green'], bg=self.colors['bg_medium'])
        self.durum_label.pack(side=tk.LEFT, padx=(5, 0))
        
        # Ana panel çerçevesi
        panels_frame = tk.Frame(self.main_frame, bg=self.colors['bg_dark'])
        panels_frame.pack(fill=tk.BOTH, expand=True)
        
        # Sol taraf - Hisse siteleri paneli (geliştirilmiş)
        left_frame = tk.LabelFrame(panels_frame, text="🌐 Hisse Analiz Siteleri", 
                                  font=("Arial", 12, "bold"), fg=self.colors['accent_blue'], 
                                  bg=self.colors['bg_medium'], bd=2, relief=tk.GROOVE)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 8))
        
        # Listbox ile scrollbar
        listbox_frame = tk.Frame(left_frame, bg=self.colors['bg_medium'])
        listbox_frame.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)
        
        scrollbar_sites = tk.Scrollbar(listbox_frame, bg=self.colors['bg_light'])
        scrollbar_sites.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.sites_listbox = tk.Listbox(listbox_frame, font=("Arial", 10), 
                                       bg=self.colors['bg_light'], fg=self.colors['text_white'], 
                                       selectbackground=self.colors['accent_green'], 
                                       selectforeground='black', bd=0,
                                       yscrollcommand=scrollbar_sites.set, cursor='hand2')
        self.sites_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_sites.config(command=self.sites_listbox.yview)
        
        self.sites_listbox.bind('<Double-Button-1>', self.site_ac)
        self.sites_listbox.bind('<Button-1>', self.sites_listbox_click)
        
        # Site kontrolü için bilgi etiketi
        info_label = tk.Label(left_frame, text="💡 Çift tıklayarak siteyi aç", 
                             font=("Arial", 9), fg=self.colors['text_gray'], 
                             bg=self.colors['bg_medium'])
        info_label.pack(pady=(0, 5))
        
        # Sağ taraf - 3 panel (geliştirilmiş)
        right_frame = tk.Frame(panels_frame, bg=self.colors['bg_dark'])
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Panel 1: Piyasa Haberleri (tıklanabilir)
        panel1 = tk.LabelFrame(right_frame, text="📰 Piyasa Haberleri ve Takip", 
                              font=("Arial", 11, "bold"), fg=self.colors['accent_yellow'], 
                              bg=self.colors['bg_medium'], bd=2, relief=tk.GROOVE)
        panel1.pack(fill=tk.BOTH, expand=True, pady=(0, 8))
        
        self.haberler_text = scrolledtext.ScrolledText(panel1, height=10, font=("Arial", 9),
                                                      bg=self.colors['bg_light'], fg=self.colors['text_white'], 
                                                      wrap=tk.WORD, cursor='hand2', bd=0,
                                                      selectbackground=self.colors['accent_blue'])
        self.haberler_text.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)
        self.haberler_text.bind('<Button-1>', self.haberler_click)
        self.haberler_text.bind('<Double-Button-1>', self.haberler_double_click)
        
        # Panel 2: Twitter Takipleri (tıklanabilir)
        panel2 = tk.LabelFrame(right_frame, text="🐦 Twitter Takipleri & Trendler", 
                              font=("Arial", 11, "bold"), fg=self.colors['accent_blue'], 
                              bg=self.colors['bg_medium'], bd=2, relief=tk.GROOVE)
        panel2.pack(fill=tk.BOTH, expand=True, pady=(0, 8))
        
        self.twitter_text = scrolledtext.ScrolledText(panel2, height=10, font=("Arial", 9),
                                                     bg=self.colors['bg_light'], fg=self.colors['text_white'], 
                                                     wrap=tk.WORD, cursor='hand2', bd=0,
                                                     selectbackground=self.colors['accent_green'])
        self.twitter_text.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)
        self.twitter_text.bind('<Button-1>', self.twitter_click)
        self.twitter_text.bind('<Double-Button-1>', self.twitter_double_click)
        
        # Panel 3: Günlük Bültenler (tıklanabilir)
        panel3 = tk.LabelFrame(right_frame, text="📄 Günlük Bültenler & Raporlar", 
                              font=("Arial", 11, "bold"), fg=self.colors['accent_red'], 
                              bg=self.colors['bg_medium'], bd=2, relief=tk.GROOVE)
        panel3.pack(fill=tk.BOTH, expand=True)
        
        self.bulten_text = scrolledtext.ScrolledText(panel3, height=6, font=("Arial", 9),
                                                    bg=self.colors['bg_light'], fg=self.colors['text_white'], 
                                                    wrap=tk.WORD, cursor='hand2', bd=0,
                                                    selectbackground=self.colors['accent_red'])
        self.bulten_text.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)
        self.bulten_text.bind('<Button-1>', self.bulten_click)
        self.bulten_text.bind('<Double-Button-1>', self.bulten_double_click)
        
        # Alt bilgi çubuğu
        bottom_frame = tk.Frame(self.main_frame, bg=self.colors['bg_medium'], height=30)
        bottom_frame.pack(fill=tk.X, pady=(10, 0))
        
        zaman_label = tk.Label(bottom_frame, text=f"⏰ Son güncelleme: {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}", 
                              font=("Arial", 9), fg=self.colors['text_gray'], bg=self.colors['bg_medium'])
        zaman_label.pack(side=tk.LEFT, padx=10, pady=5)
        
        bilgi_label = tk.Label(bottom_frame, text="💻 Gelişmiş Hisse Analiz Paneli v2.0 - Tüm linkler tıklanabilir", 
                              font=("Arial", 9), fg=self.colors['text_gray'], bg=self.colors['bg_medium'])
        bilgi_label.pack(side=tk.RIGHT, padx=10, pady=5)
        
        # İlk yükleme
        self.haberleri_yukle()
        self.twitter_yukle()
        self.bulten_yukle()
        
    def hisse_sitelerini_olustur(self, hisse_kodu):
        hisse_kodu2 = hisse_kodu.lower().replace('is', '').replace('bank', '')
        
        return [
            f"https://www.turkishbulls.com/SignalPage.aspx?lang=en&Ticker={hisse_kodu}",
            f"https://analizim.halkyatirim.com.tr/Financial/ScoreCardDetail?hisseKod={hisse_kodu}",
            f"https://fintables.com/sirketler/{hisse_kodu}",
            f"https://www.isyatirim.com.tr/tr-tr/analiz/hisse/Sayfalar/sirket-karti.aspx?hisse={hisse_kodu}",
            "https://temettuhisseleri.com/",
            f"https://tr.tradingview.com/chart/UdPLH0fN/?symbol=BIST%3A{hisse_kodu}",
            "https://app.sentimentalgo.com/dashboard",
            f"https://x.com/search?q={hisse_kodu}&src=typed_query",
            f"https://x.com/search?q=%23{hisse_kodu}&src=typed_query&f=live",
            f"https://myfinans.net/markets?symbol={hisse_kodu}",
            f"https://bigpara.hurriyet.com.tr/borsa/hisse-fiyatlari/{hisse_kodu}-{hisse_kodu2}-detay/",
            f"https://www.borsadirekt.com//sirket-karti/{hisse_kodu}",
            "https://eksisozluk.com/borsa-istanbul--3559807",
            f"https://uzmanpara.milliyet.com.tr/borsa/hisse-senetleri/{hisse_kodu2}-{hisse_kodu.lower()}/",
            f"https://www.foreks.com/borsa/",
            f"https://tr.investing.com/equities/{hisse_kodu2}",
            f"https://www.matriksdata.com/website/sirket-karti/{hisse_kodu}",
            f"https://www.paragaranti.com/hisse-senetleri/{hisse_kodu}",
            f"https://www.stockrt.com/stock/{hisse_kodu}",
            f"https://finans.mynet.com/borsa/hisseler/{hisse_kodu}/",
            f"https://temettuhisseleri.com/",
            f"https://halkarz.com/"
        ]
    
    def analiz_baslat(self):
        hisse_kodu = self.hisse_entry.get().upper().strip()
        if not hisse_kodu:
            self.durum_guncelle("❌ Hisse kodu giriniz!", "red")
            messagebox.showwarning("Uyarı", "Lütfen bir hisse kodu giriniz!")
            return
        
        self.durum_guncelle(f"⏳ {hisse_kodu} için siteler hazırlanıyor...", "yellow")
        
        # Siteleri listele
        siteler = self.hisse_sitelerini_olustur(hisse_kodu)
        
        self.sites_listbox.delete(0, tk.END)
        for i, site in enumerate(siteler, 1):
            site_name = self.site_adini_al(site, hisse_kodu)
            self.sites_listbox.insert(tk.END, f"🌐 {i:2d}. {site_name}")
        
        self.mevcut_siteler = siteler
        self.durum_guncelle(f"✅ {hisse_kodu} için {len(siteler)} site hazır!", "green")
        
        # Otomatik panelleri yenileme
        threading.Thread(target=self.tum_panelleri_yenile, daemon=True).start()
    
    def site_adini_al(self, url, hisse_kodu):
        site_names = {
            "turkishbulls.com": "Turkish Bulls - Sinyal",
            "analizim.halkyatirim.com.tr": "Halk Yatırım - Analiz",
            "fintables.com": "Fintables - Şirket Profili",
            "isyatirim.com.tr": "İş Yatırım - Şirket Kartı",
            "temettuhisseleri.com": "Temettü Hisseleri Portal",
            "tradingview.com": "TradingView - Grafik Analiz",
            "sentimentalgo.com": "Sentiment Algo Dashboard",
            "x.com/search": f"X (Twitter) - {hisse_kodu} Araması",
            "myfinans.net": "MyFinans - Piyasa Verileri",
            "bigpara.hurriyet.com.tr": "BigPara - Hisse Detayları",
            "borsadirekt.com": "Borsa Direkt - Şirket Kartı",
            "eksisozluk.com": "Ekşi Sözlük - Borsa Tartışma",
            "uzmanpara.milliyet.com.tr": "Uzman Para - Hisse Analizi",
            "foreks.com": "Foreks - Borsa Takibi",
            "investing.com": "Investing.com - Hisse Verileri",
            "matriks.com.tr": "Matriks - Hisse Takibi",
            "paragaranti.com": "Para Garanti - Hisse Analizi",
            "stockrt.com": "StockRT - Gerçek Zamanlı",
            "finans.mynet.com": "MyNet Finans - Hisse Verileri"
        }
        
        for domain, name in site_names.items():
            if domain in url:
                return name
        return url.split('//')[1].split('/')[0]
    
    def sites_listbox_click(self, event):
        # Seçilen satırı vurgula
        selection = self.sites_listbox.curselection()
        if selection:
            self.durum_guncelle(f"📌 Seçildi: {selection[0] + 1}. site - Çift tık ile aç", "blue")
    
    def site_ac(self, event=None):
        selection = self.sites_listbox.curselection()
        if selection:
            index = selection[0]
            url = self.mevcut_siteler[index]
            webbrowser.open(url)
            site_name = self.site_adini_al(url, "")
            self.durum_guncelle(f"🚀 Açıldı: {site_name}", "green")
    
    def tum_siteleri_ac(self):
        if hasattr(self, 'mevcut_siteler'):
            self.durum_guncelle("🌐 Tüm siteler açılıyor...", "blue")
            for i, url in enumerate(self.mevcut_siteler):
                webbrowser.open(url)
                time.sleep(0.8)  # Tarayıcıyı zorlamayalım
                self.durum_guncelle(f"🚀 Açılıyor: {i+1}/{len(self.mevcut_siteler)}", "blue")
            self.durum_guncelle(f"✅ {len(self.mevcut_siteler)} site başarıyla açıldı!", "green")
        else:
            self.durum_guncelle("❌ Önce hisse kodu giriniz!", "red")
            messagebox.showwarning("Uyarı", "Önce bir hisse kodu girip analiz başlatınız!")
    
    def haberleri_yukle(self):
        # Piyasa haberleri ve hashtagleri
        self.haber_linkleri = [
            ("📊 Investing.com - BIST100 Yorumları", "https://tr.investing.com/indices/ise-100-commentary"),
            ("🐦 Twitter - #BIST100 Canlı Tweetler", "https://x.com/search?q=%23bist100&src=hashtag_click&f=live"),
            ("📈 Twitter - #XU100 Trend Takibi", "https://x.com/search?q=%23xu100&src=hashtag_click&f=live"),
            ("💼 Twitter - #Borsa Genel Tartışma", "https://x.com/search?q=%23borsa&src=hashtag_click&f=live"),
            ("📰 Bloomberg HT - Piyasa Haberleri", "https://www.bloomberght.com/piyasalar"),
            ("💰 CNN Türk - Ekonomi Haberleri", "https://www.cnnturk.com/ekonomi"),
            ("📊 Hürriyet - Borsa Haberleri", "https://www.hurriyet.com.tr/ekonomi/borsa/"),
            ("🔥 Twitter - #Hisse Genel", "https://x.com/search?q=%23hisse&src=hashtag_click&f=live")
        ]
        
        self.haberler_text.delete(1.0, tk.END)
        self.haberler_text.insert(tk.END, "📰 PİYASA HABERLERİ ve TREND TAKİBİ\n")
        self.haberler_text.insert(tk.END, "="*55 + "\n\n")
        self.haberler_text.insert(tk.END, "💡 Herhangi bir satıra çift tıklayarak siteyi açabilirsiniz\n\n")
        
        for i, (name, link) in enumerate(self.haber_linkleri, 1):
            self.haberler_text.insert(tk.END, f"{i:2d}. {name}\n")
            self.haberler_text.insert(tk.END, f"    🔗 {link}\n\n")
        
        self.haberler_text.insert(tk.END, f"⏰ Son güncelleme: {datetime.now().strftime('%H:%M:%S')}")
    
    def twitter_yukle(self):
        # Twitter takip edilen hesaplar ve linkler
        self.twitter_linkleri = [
            ("@offinans - Finans Uzmanı", "https://x.com/offinans"),
            ("@borsamoruq - Borsa Moruk", "https://x.com/borsamoruq"),
            ("@fintables - Fintables Resmi", "https://x.com/fintables"),
            ("@analistim - Analist Görüşleri", "https://x.com/analistim"),
            ("@borsagundem - Borsa Gündemi", "https://x.com/borsagundem"),
            ("@ekonomist_tr - Ekonomist Türkiye", "https://x.com/ekonomist_tr"),
            ("@paraanaliz - Para Analiz", "https://x.com/paraanaliz"),
            ("@yatirimhaber - Yatırım Haberleri", "https://x.com/yatirimhaber"),
            ("@bloomberght - Bloomberg HT", "https://x.com/bloomberght"),
            ("@cnbcturk - CNBC-e Türkiye", "https://x.com/cnbcturk"),
            ("🔥 Twitter - Borsa Trendi", "https://x.com/search?q=borsa&src=trend_click&f=live"),
            ("📊 Twitter - Hisse Trendi", "https://x.com/search?q=hisse&src=trend_click&f=live")
        ]
        
        self.twitter_text.delete(1.0, tk.END)
        self.twitter_text.insert(tk.END, "🐦 TWİTTER TAKİP LİSTESİ ve TRENDLER\n")
        self.twitter_text.insert(tk.END, "="*55 + "\n\n")
        self.twitter_text.insert(tk.END, "💡 Çift tıklayarak Twitter hesabını veya trendi açabilirsiniz\n\n")
        
        for i, (name, link) in enumerate(self.twitter_linkleri, 1):
            self.twitter_text.insert(tk.END, f"{i:2d}. {name}\n")
            self.twitter_text.insert(tk.END, f"    🔗 {link}\n\n")
        
        self.twitter_text.insert(tk.END, f"⏰ Son güncelleme: {datetime.now().strftime('%H:%M:%S')}\n")
        self.twitter_text.insert(tk.END, "📈 Bu hesaplar borsa ve hisse konularında aktif paylaşımlar yapmaktadır.")
    
    def bulten_yukle(self):
        # Bülten linkleri
        self.bulten_linkleri = [
            ("Alnus Yatırım - Günlük BIST Bülteni", "https://www.alnusyatirim.com/arastirma/gunluk-bist-bulteni"),
            ("A1 Capital - Günlük Teknik Bülten", "https://a1capital.com.tr/gunluk-teknik-bulten/"),
            ("Oyak Yatırım - Araştırma Raporları", "https://www.oyakyatirim.com.tr/arastirma-raporlari"),
            ("Garanti BBVA - Günlük Bültenler", "https://www.garantibbvayatirim.com.tr/arastirma-raporlari/g%C3%BCnl%C3%BCk-b%C3%BCltenler"),
            ("İş Yatırım - Günlük Raporlar", "https://www.isyatirim.com.tr/tr-tr/analiz/Sayfalar/default.aspx"),
            ("Yapı Kredi Yatırım - Bültenler", "https://www.yapikredi.com.tr/yatirimci-iliskileri/finansal-raporlar"),
            ("Ak Yatırım - Piyasa Bülteni", "https://www.akyatirim.com.tr/Arastirma"),
            ("TEB Yatırım - Günlük Değerlendirme", "https://www.teb.com.tr/teb-yatirim/arastirma-raporlari/"),
            ("Halk Yatırım - Günlük Bülten", "https://www.halkyatirim.com.tr/arastirma-raporlari"),
            ("QNB Finansyatirim - Bültenler", "https://www.qnbfinansyatirim.com/arastirma-raporlari")
        ]
        
        self.bulten_text.delete(1.0, tk.END)
        self.bulten_text.insert(tk.END, "📄 GÜNLÜK BÜLTENLER ve ARAŞTIRMA RAPORLARI\n")
        self.bulten_text.insert(tk.END, "="*55 + "\n\n")
        self.bulten_text.insert(tk.END, "💡 Çift tıklayarak bülten sitesini açabilirsiniz\n\n")
        
        for i, (name, link) in enumerate(self.bulten_linkleri, 1):
            self.bulten_text.insert(tk.END, f"{i:2d}. {name}\n")
            self.bulten_text.insert(tk.END, f"    🔗 {link}\n\n")
        
        self.bulten_text.insert(tk.END, f"⏰ Son güncelleme: {datetime.now().strftime('%H:%M:%S')}")
    
    def haberler_click(self, event):
        self.durum_guncelle("📰 Haber seçildi - Çift tık ile aç", "blue")
    
    def haberler_double_click(self, event):
        self.link_ac_from_text(self.haberler_text, self.haber_linkleri, "📰 Haber sitesi açıldı")
    
    def twitter_click(self, event):
        self.durum_guncelle("🐦 Twitter hesabı seçildi - Çift tık ile aç", "blue")
    
    def twitter_double_click(self, event):
        self.link_ac_from_text(self.twitter_text, self.twitter_linkleri, "🐦 Twitter hesabı açıldı")
    
    def bulten_click(self, event):
        self.durum_guncelle("📄 Bülten seçildi - Çift tık ile aç", "blue")
    
    def bulten_double_click(self, event):
        self.link_ac_from_text(self.bulten_text, self.bulten_linkleri, "📄 Bülten sitesi açıldı")
    
    def link_ac_from_text(self, text_widget, link_listesi, success_message):
        try:
            # Mevcut satırı al
            current_line_num = int(text_widget.index(tk.INSERT).split('.')[0])
            current_line = text_widget.get(f"{current_line_num}.0", f"{current_line_num}.end")
            
            # Satır numarasına göre linki bul
            line_number = None
            for line in current_line:
                if line.isdigit():
                    line_number = int(line)
                    break
            
            if current_line.strip().startswith(('1', '2', '3', '4', '5', '6', '7', '8', '9')):
                # Satır numarasını çıkar
                parts = current_line.strip().split('.')
                if len(parts) > 0:
                    try:
                        line_num = int(parts[0].strip()) - 1
                        if 0 <= line_num < len(link_listesi):
                            name, url = link_listesi[line_num]
                            webbrowser.open(url)
                            self.durum_guncelle(f"✅ {success_message}: {name}", "green")
                            return
                    except (ValueError, IndexError):
                        pass
            
            # URL içeren satırları ara
            url_match = re.search(r'https?://[^\s]+', current_line)
            if url_match:
                url = url_match.group()
                webbrowser.open(url)
                self.durum_guncelle(f"✅ {success_message}", "green")
            else:
                # Başarısız durumda yakın satırlara bak
                for i in range(max(1, current_line_num - 2), min(current_line_num + 3, int(text_widget.index('end').split('.')[0]))):
                    line = text_widget.get(f"{i}.0", f"{i}.end")
                    url_match = re.search(r'https?://[^\s]+', line)
                    if url_match:
                        url = url_match.group()
                        webbrowser.open(url)
                        self.durum_guncelle(f"✅ {success_message}", "green")
                        return
                
                self.durum_guncelle("❌ Link bulunamadı - Numaralı satıra tıklayın", "red")
                
        except Exception as e:
            self.durum_guncelle(f"❌ Hata: {str(e)}", "red")
    
    def tum_panelleri_yenile(self):
        self.durum_guncelle("🔄 Tüm paneller yenileniyor...", "yellow")
        
        # Threading ile panelleri yenile
        def yenile():
            self.haberleri_yukle()
            time.sleep(0.5)
            self.twitter_yukle()
            time.sleep(0.5)
            self.bulten_yukle()
            self.durum_guncelle("✅ Tüm paneller yenilendi!", "green")
        
        threading.Thread(target=yenile, daemon=True).start()
    
    def durum_guncelle(self, mesaj, renk="white"):
        color_map = {
            "red": self.colors['accent_red'],
            "green": self.colors['accent_green'], 
            "blue": self.colors['accent_blue'],
            "yellow": self.colors['accent_yellow'],
            "white": self.colors['text_white']
        }
        
        self.durum_label.config(text=mesaj, fg=color_map.get(renk, self.colors['text_white']))
        self.root.update()
        
        # Durum mesajlarını bir süre sonra temizle
        if renk in ["red", "yellow"]:
            self.root.after(5000, lambda: self.durum_label.config(text="Hazır", 
                                                                 fg=self.colors['accent_green']))
    
    def klavye_kisayollari(self):
        # Klavye kısayolları
        self.root.bind('<Control-r>', lambda e: self.tum_panelleri_yenile())
        self.root.bind('<Control-o>', lambda e: self.tum_siteleri_ac())
        self.root.bind('<F5>', lambda e: self.tum_panelleri_yenile())
        self.root.bind('<Escape>', lambda e: self.root.quit())
        
    def hakkinda_goster(self):
        hakkinda_metni = """
🚀 Gelişmiş Hisse Senedi Analiz Paneli v2.0

✨ ÖZELLİKLER:
• 20+ hisse analiz sitesi
• Tıklanabilir haber linkleri  
• Twitter trend takibi
• Günlük bülten erişimi
• Koyu tema arayüz
• Keyboard shortcuts

⌨️ KLAVYE KISAYOLLARI:
• Ctrl+R: Panelleri yenile
• Ctrl+O: Tüm siteleri aç
• F5: Yenile
• Esc: Çıkış

💡 KULLANIM:
1. Hisse kodunu girin
2. "Analiz Başlat" tıklayın
3. Sitelere çift tıklayarak erişin
4. Haber/Twitter/Bülten linklerine çift tıklayın

Geliştirici: Python/Tkinter
Sürüm: 2.0 - Enhanced Edition
        """
        messagebox.showinfo("Hakkında", hakkinda_metni)
    
    def run(self):
        # Klavye kısayollarını etkinleştir
        self.klavye_kisayollari()
        
        # Menü çubuğu ekle
        menubar = tk.Menu(self.root, bg=self.colors['bg_medium'], fg=self.colors['text_white'])
        self.root.config(menu=menubar)
        
        # Program menüsü
        program_menu = tk.Menu(menubar, tearoff=0, bg=self.colors['bg_medium'], 
                              fg=self.colors['text_white'])
        menubar.add_cascade(label="Program", menu=program_menu)
        program_menu.add_command(label="🔄 Tüm Panelleri Yenile (Ctrl+R)", 
                                command=self.tum_panelleri_yenile)
        program_menu.add_command(label="🌐 Tüm Siteleri Aç (Ctrl+O)", 
                                command=self.tum_siteleri_ac)
        program_menu.add_separator()
        program_menu.add_command(label="❓ Hakkında", command=self.hakkinda_goster)
        program_menu.add_separator()
        program_menu.add_command(label="🚪 Çıkış (Esc)", command=self.root.quit)
        
        # Yardım menüsü
        yardim_menu = tk.Menu(menubar, tearoff=0, bg=self.colors['bg_medium'], 
                             fg=self.colors['text_white'])
        menubar.add_cascade(label="Yardım", menu=yardim_menu)
        yardim_menu.add_command(label="💡 Kullanım Kılavuzu", 
                               command=lambda: messagebox.showinfo("Kullanım", 
                               "1. Hisse kodu girin\n2. Analiz Başlat'a tıklayın\n3. Çift tık ile siteleri açın\n4. Panellerdeki linklere çift tıklayın"))
        yardim_menu.add_command(label="⌨️ Klavye Kısayolları", 
                               command=lambda: messagebox.showinfo("Kısayollar", 
                               "Ctrl+R: Yenile\nCtrl+O: Tüm siteleri aç\nF5: Yenile\nEsc: Çıkış"))
        
        # Ana döngüyü başlat
        try:
            self.root.mainloop()
        except KeyboardInterrupt:
            self.root.quit()

if __name__ == "__main__":
    # Gerekli kütüphaneler kontrol
    try:
        import requests
        from bs4 import BeautifulSoup
    except ImportError:
        print("❌ Eksik kütüphaneler tespit edildi!")
        print("📦 Yüklemek için: pip install requests beautifulsoup4")
        input("Devam etmek için Enter'a basın...")
        
    print("🚀 Gelişmiş Hisse Senedi Analiz Paneli v2.0 başlatılıyor...")
    print("💻 Geliştirici: Python/Tkinter")
    print("✨ Tüm linkler tıklanabilir hale getirildi!")
    print("-" * 50)
    
    # Uygulamayı başlat
    try:
        app = GelismisHisseAnalysPaneli()
        app.run()
    except Exception as e:
        print(f"❌ Program başlatılırken hata: {e}")
        input("Çıkmak için Enter'a basın...")