from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, ElementClickInterceptedException, StaleElementReferenceException
import time
import random

# Kullanıcı adı ve şifre bilgilerinizi girin
USERNAME = "tambenliktr"
PASSWORD = "galaman12"
TARGET_ACCOUNTS = [
    "oburcan", "idilyazar", "emrahablak", "jahrein", "hideaturkiye", "gizzceramic", 
    "masabasiatolye", "elisaydemir", "aydankumpas", "mervedeniz", "vintageesintisi", 
    "englishwithlucy", "jamieoliver", "hudabeauty", "charitywater", "natgeo", 
    "apartamenttherapy", "cezmikalorifer", "iremderici", "elcinsangu",
]

# Chrome seçeneklerini ayarla
chrome_options = webdriver.ChromeOptions()
chrome_options.add_argument("--no-sandbox")
chrome_options.add_argument("--disable-dev-shm-usage")
chrome_options.add_argument("--disable-blink-features=AutomationControlled")
chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
chrome_options.add_experimental_option('useAutomationExtension', False)

# ChromeDriver başlat
driver = webdriver.Chrome(options=chrome_options)
driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

def random_sleep(min_sleep=3, max_sleep=10):
    """Rastgele bir süre arasında uyuma işlevi"""
    sleep_time = random.uniform(min_sleep, max_sleep)
    print(f"Bekleniyor: {sleep_time:.1f} saniye")
    time.sleep(sleep_time)

def close_popup_if_exists():
    """Varsa popup'ları kapatma fonksiyonu"""
    try:
        # "Şimdi Değil" veya benzeri butonları ara
        not_now_buttons = driver.find_elements(By.XPATH, "//button[contains(text(), 'Şimdi Değil') or contains(text(), 'Not Now')]")
        for btn in not_now_buttons:
            if btn.is_displayed():
                btn.click()
                random_sleep(2, 3)
                break
    except Exception:
        pass

def login():
    """Instagram'a giriş yap"""
    print("Instagram'a giriş yapılıyor...")
    driver.get("https://www.instagram.com")
    random_sleep(5, 7)

    try:
        # Kullanıcı adı ve şifre ile giriş yap
        username_input = WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.NAME, "username"))
        )
        password_input = driver.find_element(By.NAME, "password")

        # Yavaş yavaş yazma simülasyonu
        for char in USERNAME:
            username_input.send_keys(char)
            time.sleep(random.uniform(0.1, 0.3))

        for char in PASSWORD:
            password_input.send_keys(char)
            time.sleep(random.uniform(0.1, 0.3))

        password_input.send_keys(Keys.RETURN)
        random_sleep(5, 8)

        # Popup'ları kapat
        close_popup_if_exists()
        print("Giriş başarılı!")
        return True

    except Exception as e:
        print(f"Giriş sırasında hata: {e}")
        return False

def follow_users_from_account(account_name):
    """Belirtilen hesabın takipçilerinden rastgele kullanıcıları takip et"""
    print(f"\n{account_name} hesabının takipçileri işleniyor...")
    
    try:
        # Hedef hesabın sayfasına git
        driver.get(f"https://www.instagram.com/{account_name}/")
        random_sleep(5, 7)

        # Popup'ları kapat
        close_popup_if_exists()

        # Takipçiler kısmını aç - Daha geniş selector kullan
        followers_selectors = [
            '//a[contains(@href, "/followers/")]',
            '//div[contains(text(), "takipçi") or contains(text(), "followers")]',
            '//span[contains(text(), "takipçi") or contains(text(), "followers")]/../..'
        ]

        followers_button = None
        for selector in followers_selectors:
            try:
                followers_button = WebDriverWait(driver, 10).until(
                    EC.element_to_be_clickable((By.XPATH, selector))
                )
                break
            except TimeoutException:
                continue

        if not followers_button:
            print(f"{account_name} için takipçiler butonu bulunamadı")
            return False

        followers_button.click()
        random_sleep(5, 7)

        # Takipçiler penceresini bul - Daha esnek selector
        popup_selectors = [
            '//div[@role="dialog"]//div[contains(@style, "overflow")]',
            '//div[@role="dialog"]//div[@style]',
            '//div[contains(@class, "_aano")]',
            '//div[@role="dialog"]/div/div[2]'
        ]

        followers_popup = None
        for selector in popup_selectors:
            try:
                followers_popup = WebDriverWait(driver, 15).until(
                    EC.presence_of_element_located((By.XPATH, selector))
                )
                break
            except TimeoutException:
                continue

        if not followers_popup:
            print(f"{account_name} için takipçiler penceresi bulunamadı")
            return False

        print(f"Takipçiler penceresi açıldı - {account_name}")

        followed_count = 0
        scroll_attempts = 0
        max_scroll_attempts = 20
        consecutive_no_follow = 0
        max_consecutive_no_follow = 5

        while followed_count < 10 and scroll_attempts < max_scroll_attempts:
            try:
                # Takip et butonlarını bul - Daha esnek selectors
                follow_button_selectors = [
                    './/button[contains(text(), "Takip Et") or contains(text(), "Follow")]',
                    './/div[contains(text(), "Takip Et") or contains(text(), "Follow")]',
                    './/button[@type="button"][contains(., "Takip")]'
                ]

                buttons_found = False
                for selector in follow_button_selectors:
                    try:
                        buttons = followers_popup.find_elements(By.XPATH, selector)
                        if buttons:
                            buttons_found = True
                            break
                    except StaleElementReferenceException:
                        continue

                if not buttons_found:
                    buttons = followers_popup.find_elements(By.CSS_SELECTOR, 'button[type="button"]')
                    buttons = [btn for btn in buttons if "Takip Et" in btn.text or "Follow" in btn.text]

                follow_buttons_in_view = [btn for btn in buttons if btn.is_displayed() and btn.is_enabled()]

                if not follow_buttons_in_view:
                    consecutive_no_follow += 1
                    print(f"Bu görünümde takip edilebilir kullanıcı yok ({consecutive_no_follow}/{max_consecutive_no_follow})")
                    
                    if consecutive_no_follow >= max_consecutive_no_follow:
                        print("Çok fazla boş scroll, sonraki hesaba geçiliyor")
                        break
                else:
                    consecutive_no_follow = 0

                # Rastgele birkaç butona tıkla
                buttons_to_click = random.sample(follow_buttons_in_view, min(3, len(follow_buttons_in_view)))

                for btn in buttons_to_click:
                    if followed_count >= 10:
                        break
                    
                    try:
                        # Butona kaydır
                        driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", btn)
                        random_sleep(1, 2)
                        
                        # Tıkla
                        btn.click()
                        followed_count += 1
                        print(f"✓ Takip edildi: {followed_count}/10 - {account_name}")
                        
                        # Rastgele bekleme süresi
                        random_sleep(8, 15)
                        
                    except (ElementClickInterceptedException, StaleElementReferenceException) as e:
                        print(f"Buton tıklama hatası: {e}")
                        continue
                    except Exception as e:
                        print(f"Beklenmeyen hata: {e}")
                        continue

                # Pencereyi aşağı kaydır
                if followed_count < 10:
                    last_height = driver.execute_script("return arguments[0].scrollHeight", followers_popup)
                    driver.execute_script("arguments[0].scrollTop = arguments[0].scrollHeight", followers_popup)
                    random_sleep(3, 5)
                    
                    new_height = driver.execute_script("return arguments[0].scrollHeight", followers_popup)
                    
                    if last_height == new_height:
                        scroll_attempts += 1
                        print(f"Scroll girişimi {scroll_attempts}/{max_scroll_attempts}")
                        # Biraz daha bekle ve tekrar dene
                        random_sleep(5, 7)
                    else:
                        scroll_attempts = 0  # Başarılı scroll, sayacı sıfırla

            except StaleElementReferenceException:
                print("Element stale oldu, yeniden denenecek...")
                random_sleep(2, 3)
                continue
            except Exception as e:
                print(f"İşlem sırasında hata: {e}")
                break

        print(f"{account_name} için toplam {followed_count} kişiye takip isteği gönderildi.")
        
        # Popup'ı kapat
        try:
            close_button = driver.find_element(By.XPATH, "//button/*[name()='svg'][@aria-label='Kapat' or @aria-label='Close']/..")
            close_button.click()
            random_sleep(2, 3)
        except:
            # ESC tuşu ile kapat
            driver.find_element(By.TAG_NAME, 'body').send_keys(Keys.ESCAPE)
            random_sleep(2, 3)

        return True

    except Exception as e:
        print(f"{account_name} işlemi sırasında hata: {e}")
        return False

try:
    # Giriş yap
    if not login():
        print("Giriş yapılamadı, program sonlandırılıyor.")
        exit()

    # Her hesap için takip işlemini gerçekleştir
    for i, account in enumerate(TARGET_ACCOUNTS):
        print(f"\n{'='*50}")
        print(f"İşleniyor: {account} ({i+1}/{len(TARGET_ACCOUNTS)})")
        print(f"{'='*50}")
        
        success = follow_users_from_account(account)
        
        if success:
            # Hesaplar arası bekleme
            wait_time = random.uniform(600, 720)  # 10-12 dakika
            print(f"Sonraki hesaba geçmeden önce {wait_time/60:.1f} dakika bekleniyor...")
            time.sleep(wait_time)
        else:
            print(f"{account} hesabı atlanıyor...")
            random_sleep(30, 60)

    print("\n🎉 Tüm hedef hesaplar için işlem tamamlandı!")
    print("30 dakika bekleniyor...")
    time.sleep(random.uniform(1800, 1900))

except KeyboardInterrupt:
    print("\nKullanıcı tarafından iptal edildi.")
except Exception as e:
    print(f"Ana program hatası: {e}")
finally:
    print("Tarayıcı kapatılıyor...")
    driver.quit()