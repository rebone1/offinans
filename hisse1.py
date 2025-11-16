import yfinance as yf
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.patches import Rectangle
import seaborn as sns
from datetime import datetime, timedelta
import warnings
import talib
from scipy import stats
from sklearn.preprocessing import MinMaxScaler
from sklearn.ensemble import RandomForestRegressor
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.express as px
import time # <<--- Bu satırı ekleyin

warnings.filterwarnings('ignore')
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")

class GelismisHisseAnalizi:
    def __init__(self):
        self.hisse = None
        self.veri = None
        self.hisse_kodu = None
        self.analiz_sonuclari = {}
        
    def hisse_sec(self):
        """Kullanıcıdan hisse kodu alma ve doğrulama"""
        print("🎯 GELİŞMİŞ HİSSE SENEDİ ANALİZ SİSTEMİ")
        print("=" * 60)
        
        hisse_kodu = input("Hisse kodunu girin (örn: THYAO.IS, AAPL): ").upper().strip()
        
        # BIST hisseleri için .IS ekleme
        if not ('.' in hisse_kodu) and len(hisse_kodu) <= 6:
            hisse_kodu += '.IS'
            
        self.hisse_kodu = hisse_kodu
        
        try:
            self.hisse = yf.Ticker(hisse_kodu)
            # Son 2 yıllık detaylı veri alma
            self.veri = self.hisse.history(period="2y", interval="1d")
            
            if self.veri.empty:
                raise ValueError("Veri bulunamadı")
                
            print(f"✅ {hisse_kodu} verisi başarıyla yüklendi!")
            return True
            
        except Exception as e:
            print(f"❌ Hata: {str(e)}")
            if "Too Many Requests" in str(e) or "rate limited" in str(e).lower(): # Hata mesajını daha genel yakala
                print("⚠️ Yahoo Finance API'den çok fazla istek hatası alındı. Lütfen 5 dakika bekleyin ve tekrar deneyin.")
                time.sleep(300) # 5 dakika (300 saniye) bekle
            return False
    
    # ... (Diğer tüm metodlar aynı kalır) ...

    def temel_bilgiler(self):
        """Şirket temel bilgileri ve finansal metrikleri"""
        try:
            bilgiler = self.hisse.info
            print(f"\n📊 {self.hisse_kodu} - TEMEL BİLGİLER")
            print("=" * 50)
            
            # Temel şirket bilgileri
            alanlar = {
                'longName': 'Şirket Adı',
                'sector': 'Sektör',
                'industry': 'Endüstri',
                'country': 'Ülke',
                'website': 'Web Sitesi',
                'marketCap': 'Piyasa Değeri',
                'enterpriseValue': 'Kurumsal Değer',
                'trailingPE': 'F/K Oranı',
                'forwardPE': 'İleri F/K',
                'priceToBook': 'PD/DD Oranı',
                'dividendYield': 'Temettü Verimi (%)',
                'beta': 'Beta Katsayısı',
                'fiftyTwoWeekHigh': '52 Hafta Yüksek',
                'fiftyTwoWeekLow': '52 Hafta Düşük'
            }
            
            for key, label in alanlar.items():
                if key in bilgiler and bilgiler[key] is not None:
                    value = bilgiler[key]
                    if isinstance(value, (int, float)):
                        if key in ['marketCap', 'enterpriseValue']:
                            print(f"{label}: {value:,.0f}")
                        elif key == 'dividendYield':
                            print(f"{label}: {value*100:.2f}%")
                        else:
                            print(f"{label}: {value:.2f}")
                    else:
                        print(f"{label}: {value}")
                        
            return bilgiler
        except Exception as e:
            print(f"⚠️ Temel bilgilerde hata: {str(e)}")
            return {}
    
    def teknik_indikatörler(self):
        """Gelişmiş teknik indikatörler hesaplama"""
        print(f"\n🔧 TEKNİK İNDİKATÖRLER")
        print("=" * 40)
        
        try:
            # Temel fiyat verileri
            high = self.veri['High'].values
            low = self.veri['Low'].values
            close = self.veri['Close'].values
            volume = self.veri['Volume'].values
            
            # Hareketli ortalamalar
            self.veri['SMA_5'] = talib.SMA(close, timeperiod=5)
            self.veri['SMA_10'] = talib.SMA(close, timeperiod=10)
            self.veri['SMA_20'] = talib.SMA(close, timeperiod=20)
            self.veri['SMA_50'] = talib.SMA(close, timeperiod=50)
            self.veri['SMA_200'] = talib.SMA(close, timeperiod=200)
            
            # Üssel hareketli ortalamalar
            self.veri['EMA_12'] = talib.EMA(close, timeperiod=12)
            self.veri['EMA_26'] = talib.EMA(close, timeperiod=26)
            
            # MACD
            self.veri['MACD'], self.veri['MACD_Signal'], self.veri['MACD_Hist'] = talib.MACD(close)
            
            # RSI farklı periyotlar
            self.veri['RSI_14'] = talib.RSI(close, timeperiod=14)
            self.veri['RSI_21'] = talib.RSI(close, timeperiod=21)
            
            # Stochastic
            self.veri['Stoch_K'], self.veri['Stoch_D'] = talib.STOCH(high, low, close)
            
            # Bollinger Bands
            self.veri['BB_Upper'], self.veri['BB_Middle'], self.veri['BB_Lower'] = talib.BBANDS(close)
            
            # Williams %R
            self.veri['Williams_R'] = talib.WILLR(high, low, close)
            
            # CCI (Commodity Channel Index)
            self.veri['CCI'] = talib.CCI(high, low, close)
            
            # ATR (Average True Range)
            self.veri['ATR'] = talib.ATR(high, low, close)
            
            # ADX (Average Directional Index)
            self.veri['ADX'] = talib.ADX(high, low, close)
            
            # Volume indikatörleri
            self.veri['OBV'] = talib.OBV(close, volume)
            self.veri['Volume_SMA'] = talib.SMA(volume, timeperiod=20)
            
            # Pivot noktaları
            self.pivot_hesapla()
            
            # Son değerleri yazdırma
            son_deger = self.veri.iloc[-1]
            print(f"RSI (14): {son_deger['RSI_14']:.1f}")
            print(f"MACD: {son_deger['MACD']:.4f}")
            print(f"Stochastic %K: {son_deger['Stoch_K']:.1f}")
            print(f"Williams %R: {son_deger['Williams_R']:.1f}")
            print(f"CCI: {son_deger['CCI']:.1f}")
            print(f"ADX: {son_deger['ADX']:.1f}")
            print(f"ATR: {son_deger['ATR']:.2f}")
            
            return True
            
        except Exception as e:
            print(f"❌ Teknik indikatör hatası: {str(e)}")
            print("Lütfen 'pip install TA-Lib' komutunu çalıştırın")
            return False
    
    def pivot_hesapla(self):
        """Pivot noktaları hesaplama"""
        son_gun = self.veri.iloc[-1]
        high = son_gun['High']
        low = son_gun['Low']
        close = son_gun['Close']
        
        # Klasik pivot
        pivot = (high + low + close) / 3
        
        # Destek ve direnç seviyeleri
        self.veri['Pivot'] = pivot
        self.veri['S1'] = 2 * pivot - high
        self.veri['S2'] = pivot - (high - low)
        self.veri['R1'] = 2 * pivot - low
        self.veri['R2'] = pivot + (high - low)
        
        return pivot
    
    def fibonacci_seviyeleri(self):
        """Fibonacci düzeltme seviyeleri"""
        son_52_hafta = self.veri.tail(252)  # Son 1 yıl
        yuksek = son_52_hafta['High'].max()
        dusuk = son_52_hafta['Low'].min()
        
        fark = yuksek - dusuk
        
        fib_seviyeleri = {
            '0%': yuksek,
            '23.6%': yuksek - 0.236 * fark,
            '38.2%': yuksek - 0.382 * fark,
            '50%': yuksek - 0.5 * fark,
            '61.8%': yuksek - 0.618 * fark,
            '100%': dusuk
        }
        
        return fib_seviyeleri
    
    def hacim_analizi(self):
        """Detaylı hacim analizi"""
        print(f"\n📊 HACİM ANALİZİ")
        print("=" * 30)
        
        son_hacim = self.veri['Volume'].iloc[-1]
        ortalama_hacim = self.veri['Volume'].rolling(20).mean().iloc[-1]
        hacim_orani = son_hacim / ortalama_hacim
        
        print(f"Son Hacim: {son_hacim:,.0f}")
        print(f"20 Günlük Ort. Hacim: {ortalama_hacim:,.0f}")
        print(f"Hacim Oranı: {hacim_orani:.2f}x")
        
        if hacim_orani > 2:
            print("🔥 Anormal yüksek hacim - Güçlü hareket beklentisi")
        elif hacim_orani > 1.5:
            print("📈 Yüksek hacim - Artan ilgi")
        elif hacim_orani < 0.5:
            print("📉 Düşük hacim - Zayıf katılım")
        else:
            print("🟡 Normal hacim seviyesi")
    
    def volatilite_analizi(self):
        """Volatilite ve risk analizi"""
        print(f"\n⚡ VOLATİLİTE ANALİZİ")
        print("=" * 35)
        
        # Günlük getiriler
        gunluk_getiri = self.veri['Close'].pct_change().dropna()
        
        # Volatilite hesaplamaları
        volatilite_7gun = gunluk_getiri.tail(7).std() * np.sqrt(252) * 100
        volatilite_30gun = gunluk_getiri.tail(30).std() * np.sqrt(252) * 100
        volatilite_yillik = gunluk_getiri.std() * np.sqrt(252) * 100
        
        # VaR hesaplama (Value at Risk)
        var_95 = np.percentile(gunluk_getiri, 5) * 100
        var_99 = np.percentile(gunluk_getiri, 1) * 100
        
        print(f"7 Günlük Volatilite: %{volatilite_7gun:.1f}")
        print(f"30 Günlük Volatilite: %{volatilite_30gun:.1f}")
        print(f"Yıllık Volatilite: %{volatilite_yillik:.1f}")
        print(f"VaR (95%): %{var_95:.2f}")
        print(f"VaR (99%): %{var_99:.2f}")
        
        # Risk seviyesi belirleme
        if volatilite_yillik > 40:
            risk_seviyesi = "Çok Yüksek Risk 🔴"
        elif volatilite_yillik > 25:
            risk_seviyesi = "Yüksek Risk 🟠"
        elif volatilite_yillik > 15:
            risk_seviyesi = "Orta Risk 🟡"
        else:
            risk_seviyesi = "Düşük Risk 🟢"
            
        print(f"Risk Seviyesi: {risk_seviyesi}")
        
        return volatilite_yillik
    
    def korelasyon_analizi(self):
        """Piyasa ile korelasyon analizi"""
        try:
            # BIST100 ile karşılaştırma (Türk hissesi ise)
            if '.IS' in self.hisse_kodu:
                bist = yf.Ticker("XU100.IS")
                bist_veri = bist.history(period="1y")
                
                # Ortak tarihleri bulma
                ortak_tarihler = self.veri.index.intersection(bist_veri.index)
                
                if len(ortak_tarihler) > 50:
                    hisse_getiri = self.veri.loc[ortak_tarihler]['Close'].pct_change().dropna()
                    bist_getiri = bist_veri.loc[ortak_tarihler]['Close'].pct_change().dropna()
                    
                    korelasyon = hisse_getiri.corr(bist_getiri)
                    
                    print(f"\n🔗 PİYASA KORELASYONU")
                    print("=" * 30)
                    print(f"BIST100 ile Korelasyon: {korelasyon:.3f}")
                    
                    if korelasyon > 0.7:
                        print("🔴 Güçlü pozitif korelasyon - Piyasa ile birlikte hareket")
                    elif korelasyon > 0.3:
                        print("🟡 Orta seviye korelasyon")
                    elif korelasyon < -0.3:
                        print("🔵 Negatif korelasyon - Piyasaya ters hareket")
                    else:
                        print("🟢 Düşük korelasyon - Bağımsız hareket")
                        
        except Exception as e:
            print(f"⚠️ Korelasyon analizi yapılamadı: {str(e)}")
    
    def gelismis_grafik(self):
        """Gelişmiş interaktif grafik çizimi"""
        print(f"\n📈 GRAFİK OLUŞTURULUYOR...")
        
        # Plotly ile interaktif grafik
        fig = make_subplots(
            rows=5, cols=1,
            subplot_titles=(
                f'{self.hisse_kodu} - Fiyat ve Hareketli Ortalamalar',
                'MACD',
                'RSI ve Stochastic',
                'Bollinger Bands',
                'Hacim Analizi'
            ),
            vertical_spacing=0.05,
            row_heights=[0.4, 0.15, 0.15, 0.15, 0.15]
        )
        
        # Ana fiyat grafiği
        fig.add_trace(
            go.Candlestick(
                x=self.veri.index,
                open=self.veri['Open'],
                high=self.veri['High'],
                low=self.veri['Low'],
                close=self.veri['Close'],
                name='Fiyat'
            ), row=1, col=1
        )
        
        # Hareketli ortalamalar
        for sma in ['SMA_20', 'SMA_50', 'SMA_200']:
            fig.add_trace(
                go.Scatter(
                    x=self.veri.index,
                    y=self.veri[sma],
                    name=sma,
                    line=dict(width=2)
                ), row=1, col=1
            )
        
        # MACD
        fig.add_trace(
            go.Scatter(x=self.veri.index, y=self.veri['MACD'], name='MACD', line=dict(color='blue')),
            row=2, col=1
        )
        fig.add_trace(
            go.Scatter(x=self.veri.index, y=self.veri['MACD_Signal'], name='Signal', line=dict(color='red')),
            row=2, col=1
        )
        fig.add_trace(
            go.Bar(x=self.veri.index, y=self.veri['MACD_Hist'], name='Histogram'),
            row=2, col=1
        )
        
        # RSI
        fig.add_trace(
            go.Scatter(x=self.veri.index, y=self.veri['RSI_14'], name='RSI', line=dict(color='purple')),
            row=3, col=1
        )
        fig.add_hline(y=70, line_dash="dash", line_color="red", row=3, col=1)
        fig.add_hline(y=30, line_dash="dash", line_color="green", row=3, col=1)
        
        # Stochastic
        fig.add_trace(
            go.Scatter(x=self.veri.index, y=self.veri['Stoch_K'], name='%K', line=dict(color='orange')),
            row=3, col=1
        )
        
        # Bollinger Bands
        fig.add_trace(
            go.Scatter(x=self.veri.index, y=self.veri['BB_Upper'], name='BB Üst', line=dict(color='gray')),
            row=4, col=1
        )
        fig.add_trace(
            go.Scatter(x=self.veri.index, y=self.veri['BB_Lower'], name='BB Alt', line=dict(color='gray')),
            row=4, col=1
        )
        fig.add_trace(
            go.Scatter(x=self.veri.index, y=self.veri['Close'], name='Fiyat', line=dict(color='black')),
            row=4, col=1
        )
        
        # Hacim
        fig.add_trace(
            go.Bar(x=self.veri.index, y=self.veri['Volume'], name='Hacim', marker_color='lightblue'),
            row=5, col=1
        )
        
        fig.update_layout(
            title=f'{self.hisse_kodu} - Kapsamlı Teknik Analiz',
            height=1200,
            showlegend=True
        )
        
        fig.show()
    
    def makine_ogrenmesi_tahmini(self):
        """Makine öğrenmesi ile fiyat tahmini"""
        print(f"\n🤖 MAKİNE ÖĞRENMESİ TAHMİNİ")
        print("=" * 40)
        
        try:
            # Özellik mühendisliği
            veri_ml = self.veri.copy()
            veri_ml['Gelecek_Fiyat'] = veri_ml['Close'].shift(-5)  # 5 gün sonraki fiyat
            
            # Özellikler
            ozellikler = [
                'RSI_14', 'MACD', 'Stoch_K', 'Williams_R', 'CCI', 'ADX',
                'SMA_5', 'SMA_20', 'SMA_50', 'Volume'
            ]
            
            # NaN değerleri temizleme
            veri_temiz = veri_ml[ozellikler + ['Gelecek_Fiyat']].dropna()
            
            if len(veri_temiz) < 100:
                print("⚠️ Yeterli veri yok, tahmin yapılamadı")
                return
            
            X = veri_temiz[ozellikler]
            y = veri_temiz['Gelecek_Fiyat']
            
            # Eğitim ve test verileri
            bolme_noktasi = int(len(X) * 0.8)
            X_train, X_test = X[:bolme_noktasi], X[bolme_noktasi:]
            y_train, y_test = y[:bolme_noktasi], y[bolme_noktasi:]
            
            # Model eğitimi
            model = RandomForestRegressor(n_estimators=100, random_state=42)
            model.fit(X_train, y_train)
            
            # Tahmin doğruluğu
            skor = model.score(X_test, y_test)
            
            # Son verilerle tahmin
            son_veriler = X.iloc[-1:].values
            tahmin = model.predict(son_veriler)[0]
            mevcut_fiyat = self.veri['Close'].iloc[-1]
            
            degisim_yuzde = ((tahmin - mevcut_fiyat) / mevcut_fiyat) * 100
            
            print(f"Model Doğruluğu: %{skor*100:.1f}")
            print(f"Mevcut Fiyat: {mevcut_fiyat:.2f}")
            print(f"5 Günlük Tahmin: {tahmin:.2f}")
            print(f"Beklenen Değişim: %{degisim_yuzde:+.2f}")
            
            if abs(degisim_yuzde) > 5:
                if degisim_yuzde > 0:
                    print("🚀 Güçlü YUKARIŞ beklentisi")
                else:
                    print("📉 Güçlü DÜŞÜŞ beklentisi")
            elif abs(degisim_yuzde) > 2:
                if degisim_yuzde > 0:
                    print("📈 Hafif yükseliş beklentisi")
                else:
                    print("📉 Hafif düşüş beklentisi")
            else:
                print("➡️ Yatay seyir beklentisi")
                
        except Exception as e:
            print(f"⚠️ ML tahmini yapılamadı: {str(e)}")
    
    def kapsamli_yorum(self):
        """Kapsamlı analiz yorumu ve öneriler"""
        print(f"\n🎯 KAPSAMLI ANALİZ YORUMU")
        print("=" * 50)
        
        son_veri = self.veri.iloc[-1]
        rsi = son_veri['RSI_14']
        macd = son_veri['MACD']
        macd_signal = son_veri['MACD_Signal']
        stoch_k = son_veri['Stoch_K']
        williams_r = son_veri['Williams_R']
        adx = son_veri['ADX']
        
        # Puan sistemi
        teknik_puan = 0
        yorumlar = []
        
        # RSI analizi
        if rsi < 30:
            teknik_puan += 2
            yorumlar.append("🟢 RSI aşırı satım bölgesinde - güçlü AL sinyali")
        elif rsi < 40:
            teknik_puan += 1
            yorumlar.append("🟡 RSI düşük seviyede - potansiyel AL fırsatı")
        elif rsi > 70:
            teknik_puan -= 2
            yorumlar.append("🔴 RSI aşırı alım bölgesinde - SAT sinyali")
        elif rsi > 60:
            teknik_puan -= 1
            yorumlar.append("🟡 RSI yüksek seviyede - temkinli olun")
        
        # MACD analizi
        if macd > macd_signal and macd > 0:
            teknik_puan += 2
            yorumlar.append("🟢 MACD güçlü pozitif - momentum yukarı")
        elif macd > macd_signal:
            teknik_puan += 1
            yorumlar.append("🟡 MACD pozitif kesişim - ivme artıyor")
        elif macd < macd_signal and macd < 0:
            teknik_puan -= 2
            yorumlar.append("🔴 MACD güçlü negatif - momentum aşağı")
        
        # Stochastic analizi
        if stoch_k < 20:
            teknik_puan += 1
            yorumlar.append("🟢 Stochastic aşırı satım - toparlanma beklentisi")
        elif stoch_k > 80:
            teknik_puan -= 1
            yorumlar.append("🔴 Stochastic aşırı alım - düzeltme riski")
        
        # ADX trend gücü
        if adx > 25:
            if son_veri['Close'] > son_veri['SMA_20']:
                teknik_puan += 1
                yorumlar.append("🟢 Güçlü yükseliş trendi devam ediyor")
            else:
                teknik_puan -= 1
                yorumlar.append("🔴 Güçlü düşüş trendi devam ediyor")
        else:
            yorumlar.append("🟡 Zayıf trend - konsolidasyon dönemi")
        
        # Hareketli ortalama analizi
        fiyat = son_veri['Close']
        sma20 = son_veri['SMA_20']
        sma50 = son_veri['SMA_50']
        sma200 = son_veri['SMA_200']
        
        if fiyat > sma20 > sma50 > sma200:
            teknik_puan += 2
            yorumlar.append("🚀 Tüm hareketli ortalamalar pozitif dizilimde")
        elif fiyat > sma20 > sma50:
            teknik_puan += 1
            yorumlar.append("📈 Kısa-orta vadeli trend pozitif")
        elif fiyat < sma20 < sma50 < sma200:
            teknik_puan -= 2
            yorumlar.append("📉 Tüm hareketli ortalamalar negatif dizilimde")
        
        # Bollinger Bands pozisyonu
        bb_ust = son_veri['BB_Upper']
        bb_alt = son_veri['BB_Lower']
        
        if fiyat > bb_ust:
            yorumlar.append("⚠️ Bollinger üst bandının üzerinde - aşırı alım")
        elif fiyat < bb_alt:
            yorumlar.append("💎 Bollinger alt bandının altında - aşırı satım fırsatı")
        
        # Fibonacci seviyeleri
        fib_seviyeleri = self.fibonacci_seviyeleri()
        
        # Yorumları yazdırma
        print("📋 TEKNİK SİNYALLER:")
        for yorum in yorumlar:
            print(f"   {yorum}")
        
        # Genel değerlendirme
        print(f"\n⚖️ GENEL DEĞERLENDİRME:")
        print(f"Teknik Analiz Puanı: {teknik_puan}/10")
        
        if teknik_puan >= 4:
            genel_yorum = "🟢 GÜÇLÜ ALIM - Teknik göstergeler pozitif"
            risk_seviyesi = "Düşük-Orta"
            tavsiye = "Pozisyon açmak için uygun zaman"
        elif teknik_puan >= 1:
            genel_yorum = "🟡 HAFİF POZİTİF - Temkinli alım"
            risk_seviyesi = "Orta"
            tavsiye = "Kademeli giriş stratejisi"
        elif teknik_puan >= -1:
            genel_yorum = "🟡 NÖTR - Bekleme pozisyonu"
            risk_seviyesi = "Orta"
            tavsiye = "Net sinyal bekleyin"
        elif teknik_puan >= -4:
            genel_yorum = "🔴 HAFİF NEGATİF - Temkinli satış"
            risk_seviyesi = "Orta-Yüksek"
            tavsiye = "Pozisyon azaltma düşünülebilir"
        else:
            genel_yorum = "🔴 GÜÇLÜ SATIM - Teknik göstergeler negatif"
            risk_seviyesi = "Yüksek"
            tavsiye = "Pozisyonu kapatmayı düşünün"
        
        print(f"\n🎯 SONUÇ: {genel_yorum}")
        print(f"🛡️ Risk Seviyesi: {risk_seviyesi}")
        print(f"💡 Tavsiye: {tavsiye}")
        
        # Fibonacci seviyeleri analizi
        print(f"\n🔢 FİBONACCİ SEVİYELERİ:")
        for seviye, deger in fib_seviyeleri.items():
            if abs(fiyat - deger) / fiyat < 0.02:  # %2 tolerans
                print(f"   🎯 {seviye}: {deger:.2f} - YAKIN SEVİYE")
            else:
                print(f"   {seviye}: {deger:.2f}")
        
        # Pivot noktaları
        pivot = son_veri['Pivot']
        s1 = son_veri['S1']
        s2 = son_veri['S2']
        r1 = son_veri['R1']
        r2 = son_veri['R2']
        
        print(f"\n🔄 PIVOT NOKTALARI:")
        print(f"   Direnç 2: {r2:.2f}")
        print(f"   Direnç 1: {r1:.2f}")
        print(f"   Pivot: {pivot:.2f}")
        print(f"   Destek 1: {s1:.2f}")
        print(f"   Destek 2: {s2:.2f}")
        
        # Hedef fiyat tahmini
        if teknik_puan > 0:
            hedef_yukari = fiyat * 1.05 if fiyat < r1 else r2
            print(f"\n📈 HEDEF FİYAT (Yukarı): {hedef_yukari:.2f}")
        
        if teknik_puan < 0:
            hedef_asagi = fiyat * 0.95 if fiyat > s1 else s2
            print(f"\n📉 HEDEF FİYAT (Aşağı): {hedef_asagi:.2f}")
        
        # Stop loss önerileri
        atr = son_veri['ATR']
        print(f"\n🛑 STOP LOSS ÖNERİLERİ:")
        print(f"   Tight SL: {fiyat - atr:.2f} (-{atr/fiyat*100:.1f}%)")
        print(f"   Normal SL: {fiyat - 2*atr:.2f} (-{2*atr/fiyat*100:.1f}%)")
        print(f"   Gevşek SL: {fiyat - 3*atr:.2f} (-{3*atr/fiyat*100:.1f}%)")
        
        return teknik_puan
    
    def sektor_karsilastirma(self):
        """Sektör karşılaştırma analizi"""
        try:
            print(f"\n🏭 SEKTÖR KARŞILAŞTIRMA")
            print("=" * 35)
            
            # Şirket bilgilerini al
            info = self.hisse.info
            sektor = info.get('sector', 'Bilinmiyor')
            
            # Sektör ETF'leri ile karşılaştırma
            sektor_etf_map = {
                'Technology': 'XLK',
                'Healthcare': 'XLV',
                'Financial Services': 'XLF',
                'Consumer Cyclical': 'XLY',
                'Consumer Defensive': 'XLP',
                'Energy': 'XLE',
                'Industrials': 'XLI',
                'Materials': 'XLB',
                'Real Estate': 'XLRE',
                'Utilities': 'XLU'
            }
            
            etf_kodu = sektor_etf_map.get(sektor)
            
            if etf_kodu:
                sektor_etf = yf.Ticker(etf_kodu)
                sektor_veri = sektor_etf.history(period="1y")
                
                # Performans karşılaştırması
                hisse_performans = (self.veri['Close'].iloc[-1] / self.veri['Close'].iloc[-252] - 1) * 100
                sektor_performans = (sektor_veri['Close'].iloc[-1] / sektor_veri['Close'].iloc[-252] - 1) * 100
                
                print(f"Sektör: {sektor}")
                print(f"Hisse 1Y Performans: %{hisse_performans:+.1f}")
                print(f"Sektör 1Y Performans: %{sektor_performans:+.1f}")
                print(f"Göreceli Performans: %{hisse_performans - sektor_performans:+.1f}")
                
                if hisse_performans > sektor_performans + 5:
                    print("🏆 Sektörden güçlü performans")
                elif hisse_performans > sektor_performans:
                    print("📈 Sektörden iyi performans")
                elif hisse_performans < sektor_performans - 5:
                    print("📉 Sektörden zayıf performans")
                else:
                    print("🟡 Sektörle paralel performans")
            else:
                print(f"Sektör: {sektor} - Karşılaştırma verisi yok")
                
        except Exception as e:
            print(f"⚠️ Sektör karşılaştırması yapılamadı: {str(e)}")
    
    def momentum_analizi(self):
        """Detaylı momentum analizi"""
        print(f"\n⚡ MOMENTUM ANALİZİ")
        print("=" * 30)
        
        # Farklı periyotlarda momentum
        momentum_1h = (self.veri['Close'].iloc[-1] / self.veri['Close'].iloc[-2] - 1) * 100
        momentum_1g = (self.veri['Close'].iloc[-1] / self.veri['Close'].iloc[-5] - 1) * 100
        momentum_1a = (self.veri['Close'].iloc[-1] / self.veri['Close'].iloc[-22] - 1) * 100
        momentum_3a = (self.veri['Close'].iloc[-1] / self.veri['Close'].iloc[-66] - 1) * 100
        
        print(f"1 Hafta Momentum: %{momentum_1h:+.2f}")
        print(f"1 Ay Momentum: %{momentum_1g:+.2f}")
        print(f"3 Ay Momentum: %{momentum_1a:+.2f}")
        print(f"6 Ay Momentum: %{momentum_3a:+.2f}")
        
        # Momentum skoru
        momentum_skor = 0
        if momentum_1h > 2: momentum_skor += 1
        elif momentum_1h < -2: momentum_skor -= 1
        
        if momentum_1g > 5: momentum_skor += 2
        elif momentum_1g < -5: momentum_skor -= 2
        
        if momentum_1a > 10: momentum_skor += 2
        elif momentum_1a < -10: momentum_skor -= 2
        
        print(f"\n📊 Momentum Skoru: {momentum_skor}/5")
        
        if momentum_skor >= 3:
            print("🚀 Güçlü momentum - trend devam edebilir")
        elif momentum_skor >= 1:
            print("📈 Pozitif momentum")
        elif momentum_skor <= -3:
            print("📉 Güçlü negatif momentum")
        elif momentum_skor <= -1:
            print("📉 Negatif momentum")
        else:
            print("🟡 Nötr momentum")
    
    def likidite_analizi(self):
        """Likidite ve spread analizi"""
        print(f"\n💧 LİKİDİTE ANALİZİ")
        print("=" * 30)
        
        # Bid-Ask spread tahmini (High-Low farkından)
        ortalama_spread = ((self.veri['High'] - self.veri['Low']) / self.veri['Close']).rolling(20).mean().iloc[-1] * 100
        
        # Hacim bazlı likidite
        ortalama_hacim = self.veri['Volume'].rolling(20).mean().iloc[-1]
        son_hacim = self.veri['Volume'].iloc[-1]
        
        # Fiyat etkisi (price impact)
        fiyat_volatilite = self.veri['Close'].pct_change().rolling(20).std().iloc[-1] * 100
        
        print(f"Tahmini Spread: %{ortalama_spread:.3f}")
        print(f"Ortalama Günlük Hacim: {ortalama_hacim:,.0f}")
        print(f"Son Hacim: {son_hacim:,.0f}")
        print(f"Fiyat Volatilitesi: %{fiyat_volatilite:.2f}")
        
        # Likidite skoru
        if ortalama_spread < 0.1 and son_hacim > ortalama_hacim:
            likidite_durumu = "🟢 Yüksek Likidite"
        elif ortalama_spread < 0.2:
            likidite_durumu = "🟡 Orta Likidite"
        else:
            likidite_durumu = "🔴 Düşük Likidite"
        
        print(f"Likidite Durumu: {likidite_durumu}")
    
    def ozellik_muhendisligi(self):
        """Makine öğrenmesi için gelişmiş özellik mühendisliği"""
        veri_kopyasi = self.veri.copy()
        
        # Lag özellikleri
        for i in [1, 2, 3, 5, 10]:
            veri_kopyasi[f'Close_lag_{i}'] = veri_kopyasi['Close'].shift(i)
            veri_kopyasi[f'Volume_lag_{i}'] = veri_kopyasi['Volume'].shift(i)
        
        # Rolling özellikleri
        for window in [5, 10, 20]:
            veri_kopyasi[f'Close_mean_{window}'] = veri_kopyasi['Close'].rolling(window).mean()
            veri_kopyasi[f'Close_std_{window}'] = veri_kopyasi['Close'].rolling(window).std()
            veri_kopyasi[f'Volume_mean_{window}'] = veri_kopyasi['Volume'].rolling(window).mean()
        
        # Momentum özellikleri
        veri_kopyasi['ROC_5'] = ((veri_kopyasi['Close'] / veri_kopyasi['Close'].shift(5)) - 1) * 100
        veri_kopyasi['ROC_10'] = ((veri_kopyasi['Close'] / veri_kopyasi['Close'].shift(10)) - 1) * 100
        veri_kopyasi['ROC_20'] = ((veri_kopyasi['Close'] / veri_kopyasi['Close'].shift(20)) - 1) * 100
        
        # Fiyat pozisyonu özellikleri
        veri_kopyasi['Price_Position_BB'] = (veri_kopyasi['Close'] - veri_kopyasi['BB_Lower']) / (veri_kopyasi['BB_Upper'] - veri_kopyasi['BB_Lower'])
        
        # Cross-over özellikleri
        veri_kopyasi['SMA_5_20_Cross'] = (veri_kopyasi['SMA_5'] > veri_kopyasi['SMA_20']).astype(int)
        veri_kopyasi['MACD_Signal_Cross'] = (veri_kopyasi['MACD'] > veri_kopyasi['MACD_Signal']).astype(int)
        
        # Volatilite özellikleri
        veri_kopyasi['Volatility_5'] = veri_kopyasi['Close'].pct_change().rolling(5).std()
        veri_kopyasi['Volatility_20'] = veri_kopyasi['Close'].pct_change().rolling(20).std()
        
        return veri_kopyasi
    
    def gelismis_ml_modeli(self):
        """Gelişmiş makine öğrenmesi modeli"""
        print(f"\n🧠 GELİŞMİŞ ML MODELİ")
        print("=" * 35)
        
        try:
            from sklearn.ensemble import GradientBoostingRegressor
            from sklearn.linear_model import LinearRegression
            from sklearn.metrics import mean_absolute_error, mean_squared_error
            
            # Gelişmiş özellik mühendisliği
            veri_ml = self.ozellik_muhendisligi()
            
            # Hedef değişken (5 gün sonraki getiri)
            veri_ml['Target_Return'] = veri_ml['Close'].pct_change(5).shift(-5) * 100
            
            # Özellik seçimi
            ozellik_kolonlari = [col for col in veri_ml.columns if col not in ['Target_Return', 'Open', 'High', 'Low', 'Close', 'Volume']]
            
            # NaN temizleme
            veri_temiz = veri_ml[ozellik_kolonlari + ['Target_Return']].dropna()
            
            if len(veri_temiz) < 200:
                print("⚠️ Yeterli veri yok")
                return
            
            X = veri_temiz[ozellik_kolonlari]
            y = veri_temiz['Target_Return']
            
            # Train-test split
            split_point = int(len(X) * 0.8)
            X_train, X_test = X[:split_point], X[split_point:]
            y_train, y_test = y[:split_point], y[split_point:]
            
            # Çoklu model ensemble
            modeller = {
                'Gradient Boosting': GradientBoostingRegressor(n_estimators=100, random_state=42),
                'Random Forest': RandomForestRegressor(n_estimators=100, random_state=42),
                'Linear Regression': LinearRegression()
            }
            
            model_sonuclari = {}
            
            for model_adi, model in modeller.items():
                model.fit(X_train, y_train)
                y_pred = model.predict(X_test)
                
                mae = mean_absolute_error(y_test, y_pred)
                rmse = np.sqrt(mean_squared_error(y_test, y_pred))
                
                model_sonuclari[model_adi] = {
                    'model': model,
                    'mae': mae,
                    'rmse': rmse,
                    'score': model.score(X_test, y_test)
                }
            
            # En iyi modeli seç
            en_iyi_model = min(model_sonuclari.items(), key=lambda x: x[1]['mae'])
            
            print(f"En İyi Model: {en_iyi_model[0]}")
            print(f"MAE: {en_iyi_model[1]['mae']:.3f}")
            print(f"RMSE: {en_iyi_model[1]['rmse']:.3f}")
            print(f"R² Score: {en_iyi_model[1]['score']:.3f}")
            
            # Son tahmin
            son_ozellikler = X.iloc[-1:].values
            tahmin = en_iyi_model[1]['model'].predict(son_ozellikler)[0]
            
            print(f"\n🎯 5 Günlük Getiri Tahmini: %{tahmin:+.2f}")
            
            if tahmin > 2:
                print("🚀 Güçlü yükseliş beklentisi")
            elif tahmin > 0.5:
                print("📈 Hafif yükseliş beklentisi")
            elif tahmin < -2:
                print("📉 Güçlü düşüş beklentisi")
            elif tahmin < -0.5:
                print("📉 Hafif düşüş beklentisi")
            else:
                print("➡️ Yatay seyir beklentisi")
            
            # Özellik önem seviyeleri
            if hasattr(en_iyi_model[1]['model'], 'feature_importances_'):
                onemler = en_iyi_model[1]['model'].feature_importances_
                onem_df = pd.DataFrame({
                    'Özellik': ozellik_kolonlari,
                    'Önem': onemler
                }).sort_values('Önem', ascending=False)
                
                print(f"\n🔍 ÖNEMLİ ÖZELLİKLER (Top 5):")
                for i in range(min(5, len(onem_df))):
                    print(f"   {onem_df.iloc[i]['Özellik']}: {onem_df.iloc[i]['Önem']:.3f}")
            
        except Exception as e:
            print(f"⚠️ Gelişmiş ML modeli hatası: {str(e)}")
    
    def risk_yonetimi(self):
        """Kapsamlı risk yönetimi analizi"""
        print(f"\n🛡️ RİSK YÖNETİMİ")
        print("=" * 30)
        
        mevcut_fiyat = self.veri['Close'].iloc[-1]
        
        # Drawdown analizi
        rolling_max = self.veri['Close'].expanding().max()
        drawdown = (self.veri['Close'] - rolling_max) / rolling_max * 100
        max_drawdown = drawdown.min()
        
        print(f"Maksimum Drawdown: %{max_drawdown:.2f}")
        
        # Sharpe ratio
        gunluk_getiri = self.veri['Close'].pct_change().dropna()
        sharpe_ratio = gunluk_getiri.mean() / gunluk_getiri.std() * np.sqrt(252)
        
        print(f"Sharpe Ratio: {sharpe_ratio:.2f}")
        
        # Beta hesaplama (BIST ile)
        try:
            if '.IS' in self.hisse_kodu:
                bist = yf.Ticker("XU100.IS")
                bist_veri = bist.history(period="1y")
                
                ortak_tarihler = self.veri.index.intersection(bist_veri.index)
                
                if len(ortak_tarihler) > 50:
                    hisse_getiri = self.veri.loc[ortak_tarihler]['Close'].pct_change().dropna()
                    bist_getiri = bist_veri.loc[ortak_tarihler]['Close'].pct_change().dropna()
                    
                    covariance = np.cov(hisse_getiri, bist_getiri)[0][1]
                    market_variance = np.var(bist_getiri)
                    beta = covariance / market_variance
                    
                    print(f"Beta Katsayısı: {beta:.2f}")
                    
                    if beta > 1.2:
                        print("🔴 Yüksek risk - Piyasadan daha volatil")
                    elif beta > 0.8:
                        print("🟡 Orta risk - Piyasa ile paralel")
                    else:
                        print("🟢 Düşük risk - Piyasadan az volatil")
        except:
            pass
        
        # Position sizing önerileri
        volatilite_yillik = gunluk_getiri.std() * np.sqrt(252) * 100
        
        print(f"\n💰 POZİSYON BOYUTLANDIRMA:")
        print(f"Muhafazakar (%1 risk): Portföyün %{100/volatilite_yillik:.1f}'i")
        print(f"Orta (%2 risk): Portföyün %{200/volatilite_yillik:.1f}'i")
        print(f"Agresif (%3 risk): Portföyün %{300/volatilite_yillik:.1f}'i")
    
    def ana_calistir(self):
        """Ana analiz fonksiyonu"""
        print("🎯 GELİŞMİŞ HİSSE SENEDİ ANALİZ SİSTEMİ BAŞLATILIYOR...")
        print("=" * 60)
        
        # Hisse seçimi
        if not self.hisse_sec():
            return
        
        # Temel bilgiler
        temel_bilgiler = self.temel_bilgiler()
        
        # Teknik indikatörler
        if self.teknik_indikatörler():
            # Analizler
            self.hacim_analizi()
            self.volatilite_analizi()
            self.momentum_analizi()
            self.likidite_analizi()
            self.korelasyon_analizi()
            self.sektor_karsilastirma()
            
            # Makine öğrenmesi
            self.makine_ogrenmesi_tahmini()
            self.gelismis_ml_modeli()
            
            # Risk yönetimi
            self.risk_yonetimi()
            
            # Kapsamlı yorum
            teknik_puan = self.kapsamli_yorum()
            
            # Grafik
            self.gelismis_grafik()
            
            print(f"\n✅ {self.hisse_kodu} ANALİZİ TAMAMLANDI!")
            print("=" * 50)
            print("📊 Analiz sonuçları yukarıda detaylandırılmıştır.")
            print("⚠️   Bu analiz yatırım tavsiyesi değildir. Kendi araştırmanızı yapın!")
        
        else:
            print("❌ Teknik analiz yapılamadı. TA-Lib kurulumunu kontrol edin.")

# Programı çalıştırma
if __name__ == "__main__":
    analiz = GelismisHisseAnalizi()
    analiz.ana_calistir()