import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, Rectangle
from PIL import Image
import os
from datetime import datetime
import numpy as np

class OffinansGorsellestirme:
    def __init__(self, kayit_yolu=r"C:\Users\ermeyen\Desktop\offinansgorseller", 
                 logo_yolu=r"C:\Users\ermeyen\Desktop\offinans\Gemini_Generated_Image_laym9dlaym9dlaym-removebg-preview.png"):
        self.kayit_yolu = kayit_yolu
        self.logo_yolu = logo_yolu
        os.makedirs(kayit_yolu, exist_ok=True)
        
        # 14 farklı görsel şablonu
        self.sablonlar = {
            1: "Haftalık Borsa Hesapları\nEn Çok Kazandıranlar",
            2: "Haftalık Borsa Hesapları\nEn Çok Kaybettirenler",
            3: "Offinans İndikatör - Saatlik\nAl Sinyali Veren Hisseler",
            4: "Günlük En Çok Konuşulan\nHisseler (Telegram)",
            5: "Offinans İndikatör - Saatlik\nSat Sinyali Veren Hisseler",
            6: "Haftalık En Çok Konuşulan\nHisseler (Telegram)",
            7: "Günlük En Çok Kazandıran\nHisseler",
            8: "Günlük En Çok Kaybettiren\nHisseler",
            9: "Haftalık En Çok Kazandıran\nHisseler",
            10: "Haftalık En Çok Kaybettiren\nHisseler",
            11: "Offinans İndikatör\nHaftalık Kar Ettiren Hisseler",
            12: "Kurumlar Analist Tavsiyeleri\nHaftalık En Karlı Pozisyonlar",
            13: "Kurumlar Analist Tavsiyeleri\nHaftalık En Zararlı Pozisyonlar",
            14: "Haftalık Borsa Hesapları\nToplam Kitle Etki Gücü Sıralaması"
        }
    
    def gorsel_olustur(self, sablon_no, veriler, dosya_adi=None):
        """
        Profesyonel borsa görseli oluşturur
        
        Args:
            sablon_no (int): 1-14 arası şablon numarası
            veriler (list): [(ticker, yuzde, aciklama), ...] formatında liste
            dosya_adi (str): Kaydedilecek dosya adı (None ise otomatik)
        """
        if sablon_no not in self.sablonlar:
            raise ValueError(f"Şablon numarası 1-14 arası olmalı. Girilen: {sablon_no}")
        
        baslik = self.sablonlar[sablon_no]
        
        # Verileri yüzdeye göre sırala (büyükten küçüğe)
        veriler = sorted(veriler, key=lambda x: abs(x[1]), reverse=True)
        
        # Figure oluştur - daha büyük ve profesyonel
        fig, ax = plt.subplots(figsize=(18, 12))
        
        # Gradient arka plan
        gradient = np.linspace(0, 1, 256).reshape(256, 1)
        gradient = np.hstack([gradient, gradient])
        
        ax.imshow(gradient, extent=[0, 1, 0, 1], transform=ax.transAxes,
                 aspect='auto', cmap='twilight_shifted', alpha=0.3, zorder=0)
        
        fig.patch.set_facecolor('#1a1a2e')
        ax.set_facecolor('#1a1a2e')
        
        # Eksen çizgilerini kaldır
        for spine in ax.spines.values():
            spine.set_visible(False)
        ax.set_xticks([])
        ax.set_yticks([])
        
        # Dekoratif kenar çerçevesi
        border = Rectangle((0.02, 0.02), 0.96, 0.96, 
                          transform=ax.transAxes,
                          facecolor='none',
                          edgecolor='#FFD700',
                          linewidth=3,
                          zorder=5)
        ax.add_patch(border)
        
        # Başlık - daha şık ve okunabilir
        ax.text(0.08, 0.91, baslik, 
                fontsize=42, fontweight='bold', color='#FFD700',
                transform=ax.transAxes, va='top', ha='left',
                fontfamily='sans-serif', linespacing=1.6,
                zorder=10)
        
        # Logo ekleme
        if self.logo_yolu and os.path.exists(self.logo_yolu):
            try:
                logo_img = Image.open(self.logo_yolu)
                
                # Logo arka planı - beyaz yuvarlak
                from matplotlib.patches import Circle
                logo_bg = Circle((0.92, 0.92), 0.055, 
                               transform=ax.transAxes, 
                               facecolor='white', 
                               edgecolor='#FFD700',
                               linewidth=3,
                               zorder=8)
                ax.add_patch(logo_bg)
                
                # Logo görseli
                from matplotlib.offsetbox import OffsetImage, AnnotationBbox
                imagebox = OffsetImage(logo_img, zoom=0.18)
                ab = AnnotationBbox(imagebox, (0.92, 0.92),
                                   frameon=False,
                                   xycoords='axes fraction',
                                   zorder=9)
                ax.add_artist(ab)
            except Exception as e:
                print(f"⚠️ Logo yüklenemedi: {e}")
        
        # Altın renkli ayırıcı çizgi - daha kalın ve şık
        ax.plot([0.08, 0.92], [0.83, 0.83], color='#FFD700', 
                linewidth=4, transform=ax.transAxes, zorder=6,
                alpha=0.8)
        
        # Gölge efekti için ikinci çizgi
        ax.plot([0.08, 0.92], [0.825, 0.825], color='#FFA500', 
                linewidth=2, transform=ax.transAxes, zorder=5,
                alpha=0.4)
        
        # Bar grafikleri - daha profesyonel
        max_yuzde = max([abs(v[1]) for v in veriler]) if veriler else 1
        bar_y_start = 0.75
        bar_height = 0.07
        bar_spacing = 0.095
        
        for i, (ticker, yuzde, aciklama) in enumerate(veriler):
            y_pos = bar_y_start - (i * bar_spacing)
            
            # Bar genişliği
            bar_width = (abs(yuzde) / max_yuzde) * 0.60
            
            # Renk belirleme - gradient efekti
            if yuzde >= 0:
                bar_color = '#10b981'  # Yeşil
                bar_shadow = '#059669'
                yuzde_text = f'+%{yuzde:.1f}'
            else:
                bar_color = '#ef4444'  # Kırmızı
                bar_shadow = '#dc2626'
                yuzde_text = f'%{yuzde:.1f}'
            
            # Gölge bar (3D efekti)
            shadow_bar = FancyBboxPatch(
                (0.075, y_pos - bar_height/2 - 0.003), 
                bar_width, bar_height,
                boxstyle=f"round,pad=0.005",
                transform=ax.transAxes,
                facecolor='#000000',
                edgecolor='none',
                alpha=0.3,
                zorder=7
            )
            ax.add_patch(shadow_bar)
            
            # Ana bar
            bar = FancyBboxPatch(
                (0.08, y_pos - bar_height/2), 
                bar_width, bar_height,
                boxstyle=f"round,pad=0.005",
                transform=ax.transAxes,
                facecolor=bar_color,
                edgecolor='white',
                linewidth=1.5,
                zorder=8
            )
            ax.add_patch(bar)
            
            # İç gradient efekti
            gradient_overlay = FancyBboxPatch(
                (0.08, y_pos), 
                bar_width, bar_height/2,
                boxstyle=f"round,pad=0.005",
                transform=ax.transAxes,
                facecolor='white',
                edgecolor='none',
                alpha=0.15,
                zorder=9
            )
            ax.add_patch(gradient_overlay)
            
            # Yüzde metni - daha büyük ve belirgin
            ax.text(0.08 + bar_width/2, y_pos, yuzde_text,
                    fontsize=26, fontweight='bold', color='white',
                    transform=ax.transAxes, va='center', ha='center',
                    fontfamily='sans-serif', zorder=10)
            
            # Ticker - daha şık
            ax.text(0.08 + bar_width + 0.025, y_pos, f'#{ticker}',
                    fontsize=24, fontweight='bold', color='#FFD700',
                    transform=ax.transAxes, va='center', ha='left',
                    fontfamily='sans-serif', zorder=10)
            
            # Açıklama - daha okunabilir
            ax.text(0.92, y_pos, aciklama,
                    fontsize=20, fontweight='normal', color='white',
                    transform=ax.transAxes, va='center', ha='right',
                    fontfamily='sans-serif', zorder=10,
                    alpha=0.9)
        
        # Alt bilgi - profesyonel dokunuş
        ax.text(0.5, 0.03, 'www.offinans.com', 
                fontsize=16, color='#FFD700',
                transform=ax.transAxes, va='bottom', ha='center',
                fontfamily='sans-serif', alpha=0.7, zorder=10)
        
        # Tarih bilgisi
        tarih = datetime.now().strftime("%d.%m.%Y")
        ax.text(0.92, 0.03, tarih, 
                fontsize=14, color='white',
                transform=ax.transAxes, va='bottom', ha='right',
                fontfamily='sans-serif', alpha=0.6, zorder=10)
        
        # Dosya adı oluştur
        if dosya_adi is None:
            sablon_adi = self.sablonlar[sablon_no].replace('\n', '_').replace(' ', '_')
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            dosya_adi = f"{sablon_no:02d}_{sablon_adi[:40]}_{timestamp}.png"
        
        # Dosya yolu
        tam_yol = os.path.join(self.kayit_yolu, dosya_adi)
        
        # Kaydet
        plt.tight_layout()
        plt.savefig(tam_yol, dpi=300, bbox_inches='tight', 
                   facecolor=fig.get_facecolor(), edgecolor='none')
        plt.close()
        
        print(f"✅ {sablon_no:2d}. Görsel kaydedildi: {os.path.basename(tam_yol)}")
        return tam_yol


# KULLANIM - 14 TANE GÖRSEL OLUŞTURMA
if __name__ == "__main__":
    print("🎨 OFFINANS PROFESYONEL BORSA GÖRSELLEŞTİRME")
    print("=" * 60)
    
    viz = OffinansGorsellestirme()
    
    # 14 FARKLI GÖRSEL İÇİN ÖRNEK VERİLER
    tum_veriler = {
        1: [  # Haftalık En Çok Kazandıranlar
            ('THYAO', 28.5, 'Türk Hava Yolları'),
            ('AKBNK', 24.3, 'Akbank'),
            ('SAHOL', 21.8, 'Sabancı Holding'),
            ('TUPRS', 18.4, 'Tüpraş'),
            ('EREGL', 15.9, 'Ereğli Demir Çelik')
        ],
        2: [  # Haftalık En Çok Kaybettirenler
            ('GARAN', -18.2, 'Garanti Bankası'),
            ('ISCTR', -15.8, 'İş Bankası (C)'),
            ('KCHOL', -13.5, 'Koç Holding'),
            ('PETKM', -11.3, 'Petkim'),
            ('VESTL', -9.1, 'Vestel')
        ],
        3: [  # Al Sinyali Veren Hisseler
            ('SISE', 22.5, 'Al Sinyali - Güçlü'),
            ('ASELS', 19.2, 'Al Sinyali - Orta'),
            ('TOASO', 16.8, 'Al Sinyali - Güçlü'),
            ('BIMAS', 14.5, 'Al Sinyali - Zayıf'),
            ('TTKOM', 12.3, 'Al Sinyali - Orta')
        ],
        4: [  # Günlük En Çok Konuşulan (Telegram)
            ('SASA', 856, '856 Mesaj'),
            ('FROTO', 742, '742 Mesaj'),
            ('DOHOL', 638, '638 Mesaj'),
            ('KOZAL', 524, '524 Mesaj'),
            ('PGSUS', 418, '418 Mesaj')
        ],
        5: [  # Sat Sinyali Veren Hisseler
            ('HALKB', -16.7, 'Sat Sinyali - Güçlü'),
            ('VAKBN', -14.2, 'Sat Sinyali - Orta'),
            ('TKFEN', -12.8, 'Sat Sinyali - Güçlü'),
            ('ARCLK', -10.5, 'Sat Sinyali - Zayıf'),
            ('YKBNK', -8.9, 'Sat Sinyali - Orta')
        ],
        6: [  # Haftalık En Çok Konuşulan (Telegram)
            ('KRDMD', 3456, '3.456 Mesaj'),
            ('EUPWR', 2987, '2.987 Mesaj'),
            ('SOKM', 2654, '2.654 Mesaj'),
            ('MGROS', 2341, '2.341 Mesaj'),
            ('BIZIM', 2108, '2.108 Mesaj')
        ],
        7: [  # Günlük En Çok Kazandıran
            ('BIMAS', 12.7, 'BİM Mağazalar'),
            ('TTKOM', 11.4, 'Türk Telekom'),
            ('ENKAI', 10.9, 'Enka İnşaat'),
            ('AEFES', 9.5, 'Anadolu Efes'),
            ('KOZAA', 8.8, 'Koza Altın')
        ],
        8: [  # Günlük En Çok Kaybettiren
            ('ULKER', -8.3, 'Ülker Bisküvi'),
            ('TAVHL', -7.6, 'TAV Havalimanları'),
            ('DOAS', -6.9, 'Doğuş Otomotiv'),
            ('CCOLA', -6.2, 'Coca-Cola İçecek'),
            ('TCELL', -5.7, 'Turkcell')
        ],
        9: [  # Haftalık En Çok Kazandıran
            ('SISE', 35.6, 'Şişe Cam'),
            ('ASELS', 32.4, 'Aselsan'),
            ('TOASO', 29.8, 'Tofaş'),
            ('OYAKC', 27.5, 'Oyak Çimento'),
            ('KORDS', 24.9, 'Kordsa')
        ],
        10: [  # Haftalık En Çok Kaybettiren
            ('GARAN', -22.4, 'Garanti Bankası'),
            ('ISCTR', -20.8, 'İş Bankası (C)'),
            ('KCHOL', -18.5, 'Koç Holding'),
            ('EREGL', -16.9, 'Ereğli Demir Çelik'),
            ('THYAO', -15.2, 'Türk Hava Yolları')
        ],
        11: [  # Haftalık Kar Ettiren Hisseler
            ('LOGO', 26.8, 'Logo Yazılım'),
            ('NETAS', 23.5, 'Netaş'),
            ('LINK', 21.3, 'Link Bilgisayar'),
            ('INDES', 19.7, 'İndeks Bilgisayar'),
            ('ESCOM', 17.4, 'Escort Teknoloji')
        ],
        12: [  # Kurumlar Analist Tavsiyeleri - En Karlı
            ('ARTMS', 25, 'Garanti BBVA'),
            ('ALTNY', 20, 'Şeker Yatırım'),
            ('MNDRS', 15, 'Gedik Yatırım'),
            ('ESEN', 10, 'Halk Bankası'),
            ('ASELS', 5, 'Marbaş')
        ],
        13: [  # Kurumlar Analist Tavsiyeleri - En Zararlı
            ('PTOFS', -18, 'TEB Yatırım'),
            ('HEKTS', -15, 'İş Yatırım'),
            ('MAVI', -12, 'Yapı Kredi Yatırım'),
            ('LOGO', -9, 'Deniz Yatırım'),
            ('BRISA', -6, 'Ata Yatırım')
        ],
        14: [  # Kitle Etki Gücü Sıralaması
            ('THYAO', 9580, '9.580 Etki Puanı'),
            ('AKBNK', 8742, '8.742 Etki Puanı'),
            ('GARAN', 8156, '8.156 Etki Puanı'),
            ('EREGL', 7923, '7.923 Etki Puanı'),
            ('SAHOL', 7548, '7.548 Etki Puanı')
        ]
    }
    
    print(f"\n📊 14 farklı görsel oluşturuluyor...")
    print("-" * 60)
    
    olusturulan = []
    for sablon_no in range(1, 15):
        try:
            dosya = viz.gorsel_olustur(sablon_no, tum_veriler[sablon_no])
            olusturulan.append(dosya)
        except Exception as e:
            print(f"❌ Şablon {sablon_no} hatası: {e}")
    
    print("\n" + "=" * 60)
    print(f"🎉 Toplam {len(olusturulan)}/14 görsel başarıyla oluşturuldu!")
    print(f"📁 Kayıt yeri: {viz.kayit_yolu}")
    print("\n💡 İpucu: Verilerinizi değiştirerek kendi görsellerinizi oluşturun!")
    print("=" * 60)