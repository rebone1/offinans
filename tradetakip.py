import requests
import pandas as pd
import json
from datetime import datetime

# python "C:\Users\Lenovo\Desktop\test\Python\tradetakip.py"

class InteractiveTradeBot:
    def __init__(self):
        self.portfolio = pd.DataFrame(columns=['Sembol', 'Maliyet', 'Miktar'])
        print("İnteraktif Portföy Takip Botu'na hoş geldiniz!")
        print("Lütfen portföyünüzdeki varlıkları girin.")
        print("Çıkmak için 'q' yazabilirsiniz.")

    def get_current_price(self, symbol):
        # Bu fonksiyon kripto paralar için CoinGecko API'sini kullanır.
        # Hisse senetleri için API entegrasyonu farklı olacaktır.
        # Basitlik için buraya manuel bir hisse senedi fiyatı ekleyebiliriz veya API'ye yönlendirebiliriz.

        coin_id_mapping = {
            'BTC': 'bitcoin',
            'ETH': 'ethereum',
            'SOL': 'solana',
            'XRP': 'ripple',
            'ADA': 'cardano',
            'DOGE': 'dogecoin',
            'BNB': 'binancecoin',
            'LTC': 'litecoin',
            # Diğer kripto paralar eklenebilir.
        }
        
        # Hisse senetleri için manuel fiyat ataması (API entegrasyonu olmadan)
        stock_prices = {
            'AAPL': 170.00,  # Apple hissesi
            'MSFT': 420.00,  # Microsoft hissesi
            'GOOGL': 180.00, # Google hissesi
            'TSLA': 185.00,  # Tesla hissesi
            # Buraya kendi hisse senedi sembollerinizi ve manuel fiyatlarını ekleyebilirsiniz.
            # Gerçek uygulamada burası dinamik bir API'den gelmeli.
        }

        if symbol.upper() in stock_prices:
            print(f"Bilgi: {symbol} için manuel olarak belirlenmiş hisse senedi fiyatı kullanılıyor.")
            return stock_prices[symbol.upper()]

        coin_id = coin_id_mapping.get(symbol.upper())

        if not coin_id:
            print(f"Uyarı: {symbol} için CoinGecko ID'si veya manuel hisse senedi fiyatı bulunamadı.")
            return None

        url = f"https://api.coingecko.com/api/v3/simple/price?ids={coin_id}&vs_currencies=usd"
        try:
            response = requests.get(url)
            response.raise_for_status() # HTTP hatalarını yakala
            data = response.json()
            if data and coin_id in data and 'usd' in data[coin_id]:
                return data[coin_id]['usd']
            else:
                print(f"Hata: {symbol} için güncel fiyat çekilemedi. API yanıtı: {data}")
                return None
        except requests.exceptions.RequestException as e:
            print(f"API isteği sırasında hata oluştu: {e}")
            return None
        except json.JSONDecodeError:
            print(f"API yanıtı JSON formatında değil: {response.text}")
            return None

    def add_asset(self):
        while True:
            symbol = input("Varlık Sembolü (örn: BTC, ETH, AAPL) veya çıkmak için 'q': ").strip().upper()
            if symbol == 'Q':
                break

            try:
                quantity = float(input(f"{symbol} Miktarı: "))
                cost = float(input(f"{symbol} Birim Maliyeti (USD): "))
                
                # Eğer aynı sembol zaten portföyde varsa, miktar ve maliyeti güncelle
                if symbol in self.portfolio['Sembol'].values:
                    # Mevcut varlığı bul
                    idx = self.portfolio[self.portfolio['Sembol'] == symbol].index[0]
                    existing_quantity = self.portfolio.loc[idx, 'Miktar']
                    existing_cost = self.portfolio.loc[idx, 'Maliyet']

                    # Yeni ağırlıklı ortalama maliyeti hesapla
                    new_total_cost = (existing_quantity * existing_cost) + (quantity * cost)
                    new_total_quantity = existing_quantity + quantity
                    new_avg_cost = new_total_cost / new_total_quantity if new_total_quantity > 0 else 0

                    self.portfolio.loc[idx, 'Miktar'] = new_total_quantity
                    self.portfolio.loc[idx, 'Maliyet'] = new_avg_cost
                    print(f"Portföyünüzdeki {symbol} varlığı güncellendi.")
                else:
                    # Yeni varlık olarak ekle
                    new_asset = pd.DataFrame([{
                        'Sembol': symbol,
                        'Maliyet': cost,
                        'Miktar': quantity
                    }])
                    self.portfolio = pd.concat([self.portfolio, new_asset], ignore_index=True)
                    print(f"{symbol} portföyünüze eklendi.")

            except ValueError:
                print("Hatalı giriş! Miktar veya Maliyet sayı olmalı.")
            except Exception as e:
                print(f"Bir hata oluştu: {e}")

    def get_portfolio_value(self):
        total_portfolio_value = 0
        portfolio_details = []

        if self.portfolio.empty:
            return 0, []

        print("\nGüncel fiyatlar çekiliyor...")
        for index, row in self.portfolio.iterrows():
            symbol = row['Sembol']
            quantity = row['Miktar']
            cost_basis = row['Maliyet']

            current_price = self.get_current_price(symbol)

            if current_price is not None:
                current_value = quantity * current_price
                profit_loss = current_value - (quantity * cost_basis)
                
                total_portfolio_value += current_value

                portfolio_details.append({
                    'Sembol': symbol,
                    'Miktar': quantity,
                    'Maliyet': f"{cost_basis:.2f}",
                    'Güncel Fiyat': f"{current_price:.2f}",
                    'Güncel Değer': f"{current_value:.2f}",
                    'Kar/Zarar': f"{profit_loss:.2f}",
                    'Kar/Zarar (%)': f"{(profit_loss / (quantity * cost_basis) * 100):.2f}%" if (quantity * cost_basis) != 0 else "N/A"
                })
            else:
                portfolio_details.append({
                    'Sembol': symbol,
                    'Miktar': quantity,
                    'Maliyet': f"{cost_basis:.2f}",
                    'Güncel Fiyat': "N/A",
                    'Güncel Değer': "N/A",
                    'Kar/Zarar': "N/A",
                    'Kar/Zarar (%)': "N/A"
                })
        
        return total_portfolio_value, portfolio_details

    def generate_report(self):
        total_portfolio_value, details = self.get_portfolio_value()

        report = "\n--- Anlık Portföy Raporu ---\n"
        report += f"Rapor Tarihi: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        report += "----------------------------\n\n"

        if not details:
            report += "Portföyünüzde henüz bir varlık bulunmamaktadır. Lütfen 'Varlık Ekle' seçeneğini kullanın.\n"
        else:
            report += "Varlık Detayları:\n"
            for item in details:
                report += f"  Sembol: {item['Sembol']}\n"
                report += f"    Miktar: {item['Miktar']}\n"
                report += f"    Ortalama Maliyet: {item['Maliyet']} USD\n"
                report += f"    Güncel Fiyat: {item['Güncel Fiyat']} USD\n"
                report += f"    Güncel Değer: {item['Güncel Değer']} USD\n"
                report += f"    Kar/Zarar: {item['Kar/Zarar']} USD ({item['Kar/Zarar (%)']})\n"
                report += "  -------------------\n"
            
            report += f"\nToplam Portföy Değeri: {total_portfolio_value:.2f} USD\n"
        
        report += "----------------------------\n"
        return report

    def run(self):
        self.add_asset() # İlk başta varlık ekleme ekranını aç

        if self.portfolio.empty:
            print("Portföyünüzde hiçbir varlık tanımlanmadığı için rapor oluşturulamıyor.")
            return

        print(self.generate_report())
        print("\nBot çalışması tamamlandı. Tekrar çalıştırmak için kodu yeniden başlatın.")

# Botu başlat
if __name__ == "__main__":
    bot = InteractiveTradeBot()
    bot.run()