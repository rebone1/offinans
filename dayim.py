import random
import time
import os

class OsurukAdami:
    def __init__(self):
        self.x = 5
        self.y = 5
        self.osuruk_sayisi = 0
        
    def hareket_et(self, oyuncu_x, oyuncu_y):
        # Oyuncuya doğru hareket et
        if self.x < oyuncu_x:
            self.x += 1
        elif self.x > oyuncu_x:
            self.x -= 1
            
        if self.y < oyuncu_y:
            self.y += 1
        elif self.y > oyuncu_y:
            self.y -= 1
            
        # Rastgele osuruk
        if random.randint(1, 3) == 1:
            self.osur()
    
    def osur(self):
        osuruk_sesleri = ["PRRRT!", "POOF!", "BRAAP!", "PFFT!", "TOOOT!"]
        print(f"💨 {random.choice(osuruk_sesleri)}")
        self.osuruk_sayisi += 1

class Oyuncu:
    def __init__(self):
        self.x = 0
        self.y = 0
        self.can = 3
        self.puan = 0
        
    def hareket_et(self, yon):
        if yon == 'w' and self.y > 0:
            self.y -= 1
        elif yon == 's' and self.y < 9:
            self.y += 1
        elif yon == 'a' and self.x > 0:
            self.x -= 1
        elif yon == 'd' and self.x < 9:
            self.x += 1

def ekrani_temizle():
    os.system('cls' if os.name == 'nt' else 'clear')

def oyun_alani_goster(oyuncu, osuruk_adami):
    ekrani_temizle()
    
    print("🏃‍♂️ OSURUK ADAMINDAN KAÇ! 💨")
    print(f"Can: {'❤️' * oyuncu.can}  Puan: {oyuncu.puan}")
    print(f"Osuruk Sayısı: {osuruk_adami.osuruk_sayisi}")
    print("=" * 25)
    
    # 10x10 oyun alanı
    for y in range(10):
        for x in range(10):
            if x == oyuncu.x and y == oyuncu.y:
                print("🏃", end=" ")
            elif x == osuruk_adami.x and y == osuruk_adami.y:
                print("💨", end=" ")
            else:
                print("⬜", end=" ")
        print()
    
    print("\nKontroller: W(yukarı) S(aşağı) A(sol) D(sağ) Q(çıkış)")

def mesafe_hesapla(x1, y1, x2, y2):
    return abs(x1 - x2) + abs(y1 - y2)

def oyun_dongusu():
    oyuncu = Oyuncu()
    osuruk_adami = OsurukAdami()
    
    print("🏃‍♂️ OSURUK ADAMINDAN KAÇ OYUNUNA HOŞGELDİNİZ! 💨")
    print("Hedef: Osuruk adamından kaçın ve puan toplamaya çalışın!")
    print("Eğer çok yaklaşırsa canınız azalır!")
    input("Başlamak için Enter'a basın...")
    
    while oyuncu.can > 0:
        oyun_alani_goster(oyuncu, osuruk_adami)
        
        # Mesafe kontrolü
        mesafe = mesafe_hesapla(oyuncu.x, oyuncu.y, osuruk_adami.x, osuruk_adami.y)
        
        if mesafe <= 1:
            print("\n💥 OSURUK ADAMINA ÇOK YAKLAŞTINIZ!")
            print("😵 Kötü koku yüzünden can kaybettiniz!")
            oyuncu.can -= 1
            time.sleep(1)
            
            # Oyuncuyu rastgele yere taşı
            oyuncu.x = random.randint(0, 9)
            oyuncu.y = random.randint(0, 9)
            
        elif mesafe >= 5:
            oyuncu.puan += 1
            
        # Oyuncu hareketi
        try:
            hamle = input("\nHamleniz: ").lower()
            
            if hamle == 'q':
                print("Oyundan çıkılıyor...")
                break
                
            oyuncu.hareket_et(hamle)
            
            # Osuruk adamı hareketi
            osuruk_adami.hareket_et(oyuncu.x, oyuncu.y)
            
        except KeyboardInterrupt:
            print("\nOyun sonlandırıldı!")
            break
    
    # Oyun sonu
    ekrani_temizle()
    if oyuncu.can <= 0:
        print("💀 OYUN BİTTİ!")
        print("Osuruk adamı sizi yakaladı!")
    
    print(f"\n📊 SONUÇLAR:")
    print(f"Final Puanı: {oyuncu.puan}")
    print(f"Toplam Osuruk: {osuruk_adami.osuruk_sayisi}")
    print(f"Kalan Can: {oyuncu.can}")
    
    if oyuncu.puan > 20:
        print("🏆 MÜKEMMEL! Kaçma ustasısınız!")
    elif oyuncu.puan > 10:
        print("👍 İYİ! Fena değil!")
    else:
        print("😅 Daha çok pratik yapmalısınız!")

if __name__ == "__main__":
    oyun_dongusu()