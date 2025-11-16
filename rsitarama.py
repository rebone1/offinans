import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options # Chrome seçeneklerini kullanmak için import

# Eğer chromedriver PATH'te değilse Service kullanmanız gerekebilir
# from selenium.webdriver.chrome.service import Service
# CHROME_DRIVER_PATH = "/path/to/your/chromedriver.exe" # BURAYI GEREKİRSE KENDİ chromedriver.exe YOLUNUZ YAPIN


# --- Yapılandırma Ayarları (BURAYI KENDİNİZE GÖRE GEREKİRSE DÜZENLEYİN) ---

# Gidilecek web sitesinin URL'si
WEBSITE_URL = "https://tr.tradingview.com/"

# Üyelik Bilgileri
USERNAME = "uwr0n" # Belirtilen Kullanıcı Adı/E-posta
PASSWORD = "RC6MGQFM25..en**" # Belirtilen Şifre

# --- Element Locators (F12 İLE SİZİN BULDUĞUNUZ EN GÜNCEL LOCATORLAR) ---
# Buradaki locator'lar TradingView'in MEVCUT yapısına göre MUTLAKA F12 İLE KONTROL EDİLMELİDİR.

# 1. Ana sayfadaki ilk "Giriş" butonu veya kullanıcı menüsü ikonu/butonu (Sağ üstteki)
# F12 çıktınızdaki "Kullanıcı menüsünü aç" bilgisine göre XPath.
INITIAL_LOGIN_BUTTON_LOCATOR_METHOD = By.XPATH
INITIAL_LOGIN_BUTTON_LOCATOR_VALUE = "//button[@aria-label='Kullanıcı menüsünü aç']" # -> **Bu locator'ı F12 ile KESİNLİKLE doğrulayın!**


# 2. Kullanıcı ikonuna tıkladıktan sonra açılan MENÜdeki "Giriş" seçeneği
# Menüdeki menuitem "Giriş".
LOGIN_MENU_ITEM_LOCATOR_METHOD = By.XPATH
LOGIN_MENU_ITEM_LOCATOR_VALUE = "//div[@role='menuitem'][contains(.,'Giriş')] | //button[@role='menuitem'][contains(.,'Giriş')]" # -> **Bu locator'ı F12 ile KESİNLİKLE doğrulayın!**


# 3. Açılan login penceresindeki "E-posta" ile giriş butonu
# Sizin F12'den bulduğunuz NAME="E-posta" bilgisiyle güncellenmişti.
EMAIL_LOGIN_OPTION_METHOD = By.NAME # Metodu By.NAME
EMAIL_LOGIN_OPTION_VALUE = "E-posta" # -> **F12'den bulduğunuz name="E-posta" değeri!**


# 4. "E-posta" butonuna tıkladıktan SONRA görünen E-posta/Kullanıcı Adı input alanı
# Sizin F12'den bulduğunuz ID="id_username" bilgisi.
USERNAME_FIELD_LOCATOR_METHOD = By.ID # Metodu By.ID
USERNAME_FIELD_LOCATOR_VALUE = "id_username" # -> **F12'den bulduğunuz id="id_username" değeri!**

# 5. E-posta seçeneğine tıkladıktan SONRA görünen Şifre input alanı
# Sizin F12'den bulduğunuz ID="id_password" bilgisi.
PASSWORD_FIELD_LOCATOR_METHOD = By.ID # Metodu By.ID
PASSWORD_FIELD_LOCATOR_VALUE = "id_password" # -> **F12'den bulduğunuz id="id_password" değeri!**

# 6. E-posta/Şifre formundaki final "Giriş Yap" butonu
# **İŞTE SİZİN EN SON F12'DEN BULDUĞUNUZ data-overflow-tooltip-text="Giriş" BİLGİSİ!**
# Bu nitelik çok güvenilir bir locator sağlar. XPath ile hedefleyelim.
FINAL_LOGIN_BUTTON_LOCATOR_METHOD = By.XPATH # Metodu By.XPATH olarak değiştirdik
FINAL_LOGIN_BUTTON_LOCATOR_VALUE = "//button[@data-overflow-tooltip-text='Giriş']" # -> **F12'den bulduğunuz data-overflow-tooltip-text='Giriş' değeri!**


# 7. Giriş yaptıktan sonraki "TAKİPÇİ" elementi
# Oturum açtıktan sonraki üst menüde veya sayfa içinde bulunan "Takipçi" linki/butonu. F12 ile inceleyin.
TAKIPCI_ELEMENT_LOCATOR_METHOD = By.XPATH # Metin bazlı XPath deneyebiliriz
TAKIPCI_ELEMENT_LOCATOR_VALUE = "//button[@aria-label='Takipçi']" # -> **"Takipçi" metnini içeren a, span veya button elementi, F12 ile KESİNLİKLE doğrulayın!**
# Alternatif (Link href'ine göre, daha stabil olabilir):
# TAKIPCI_ELEMENT_LOCATOR_METHOD = By.CSS_SELECTOR
# TAKIPCI_ELEMENT_LOCATOR_VALUE = "a[href*='/markets/screener/']" # href'inde '/markets/screener/' geçen a elementi (F12 ile href değerini doğrulayın!)


# WebDriver'ın yolu (eğer chromedriver PATH'te değilse - genellikle gerekli değildir)
# from selenium.webdriver.chrome.service import Service
# CHROME_DRIVER_PATH = "/path/to/your/chromedriver.exe" # BURAYI GEREKİRSE KENDİ chromedriver.exe YOLUNUZ YAPIN

# --- Bot Kodu ---

driver = None # driver değişkenini try bloğu dışında tanımla
try:
    # Chrome seçeneklerini yapılandır (Tarayıcı çökme hatalarını gidermeye yardımcı olabilir)
    chrome_options = Options()
    # En yaygın çözüm: GPU donanım hızlandırmasını devre dışı bırak
    chrome_options.add_argument("--disable-gpu")
    # Bazen işe yarayabilir: Gereksiz logları azaltır
    chrome_options.add_argument("--log-level=3")
    # Headless modda çalıştırmak için (pencereyi görmezsiniz, genellikle daha stabil)
    # chrome_options.add_argument("--headless")
    # chrome_options.add_argument("--no-sandbox") # Güvenlikle ilgili bazı sorunları giderebilir (nadiren gerekir)


    # WebDriver'ı başlat (Chrome örneği), yapılandırılan seçenekleri ekle
    # Eğer chromedriver PATH'te değilse Service kullanın:
    # service = Service(CHROME_DRIVER_PATH)
    # driver = webdriver.Chrome(service=service, options=chrome_options) # <-- options buraya eklendi

    # Genellikle chromedriver PATH'te olduğunu varsayarak ve options ekleyerek:
    driver = webdriver.Chrome(options=chrome_options) # <-- options buraya eklendi


    # Tarayıcı penceresini tam ekran yap (isteğe bağlı - headless modda işe yaramaz)
    driver.maximize_window()

    # TradingView anasayfasına git
    print(f"{WEBSITE_URL} adresine gidiliyor...")
    driver.get(WEBSITE_URL)

    # Elementlerin yüklenmesini beklemek için
    wait = WebDriverWait(driver, 45) # Bekleme süresini yeterince yüksek tutalım (45 saniye)

    # --- Oturum Açma Adımları (Güncellenmiş Akış) ---

    # 1. Ana sayfadaki ilk "Giriş" butonu veya kullanıcı ikonunu bekle ve tıkla
    print("Sağ üstteki kullanıcı butonu/ikonu bekleniyor...")
    try:
        initial_login_button = wait.until(
            EC.element_to_be_clickable((INITIAL_LOGIN_BUTTON_LOCATOR_METHOD, INITIAL_LOGIN_BUTTON_LOCATOR_VALUE))
        )
        print("Giriş butonu/ikonuna tıklanıyor (Fare simülasyonu ile)...")
        initial_login_button.click()
        # Açılan menünün yüklenmesi için bekleme, menüdeki Giriş seçeneğinin tıklanabilir olmasını bekle
        wait.until(EC.element_to_be_clickable((LOGIN_MENU_ITEM_LOCATOR_METHOD, LOGIN_MENU_ITEM_LOCATOR_VALUE))) # Menüdeki Giriş seçeneğini bekle
    except Exception as e:
        print(f"HATA: Adım 1 - Giriş butonu/ikonu bulunamadı veya tıklanamadı. Locator'ı (INITIAL_LOGIN_BUTTON_LOCATOR_VALUE: '{INITIAL_LOGIN_BUTTON_LOCATOR_VALUE}') F12 ile kontrol edin. Hata Detayı: {e}")
        raise


    # 2. Açılan MENÜdeki "Giriş" seçeneğini bekle ve tıkla
    print("Menüdeki 'Giriş' seçeneği bekleniyor...")
    try:
        login_menu_item = wait.until(
             EC.element_to_be_clickable((LOGIN_MENU_ITEM_LOCATOR_METHOD, LOGIN_MENU_ITEM_LOCATOR_VALUE))
        )
        print("Menüdeki 'Giriş' seçeneğine tıklanıyor...")
        login_menu_item.click()
        # Login penceresinin/modalının açılması için bekleme, modal içindeki "E-posta" butonunun tıklanabilir olmasını bekle
        wait.until(EC.element_to_be_clickable((EMAIL_LOGIN_OPTION_METHOD, EMAIL_LOGIN_OPTION_VALUE))) # Modal içindeki E-posta butonunu bekle
    except Exception as e:
        print(f"HATA: Adım 2 - Menüdeki 'Giriş' seçeneği bulunamadı veya tıklanamadı. Locator'ı (LOGIN_MENU_ITEM_LOCATOR_VALUE: '{LOGIN_MENU_ITEM_LOCATOR_VALUE}') F12 ile kontrol edin. Hata Detayı: {e}")
        raise

    # 3. Açılan login penceresindeki "E-posta" butonunu bekle ve tıkla
    print("Adım 3: Login penceresindeki 'E-posta' butonu bekleniyor...")
    try:
        email_login_option_button = wait.until(
            EC.element_to_be_clickable((EMAIL_LOGIN_OPTION_METHOD, EMAIL_LOGIN_OPTION_VALUE))
        )
        print("'E-posta' butonuna tıklanıyor...")
        email_login_option_button.click()
        # E-posta/Şifre formunun yüklenmesi için bekleme, kullanıcı adı alanının görünür olmasını bekle
        wait.until(EC.visibility_of_element_located((USERNAME_FIELD_LOCATOR_METHOD, USERNAME_FIELD_LOCATOR_VALUE))) # Kullanıcı adı alanını bekle
    except Exception as e:
        print(f"HATA: Adım 3 - Login penceresindeki 'E-posta' butonu bulunamadı veya tıklanamadı. Locator'ı (EMAIL_LOGIN_OPTION_VALUE: '{EMAIL_LOGIN_OPTION_VALUE}') F12 ile kontrol edin. Hata Detayı: {e}")
        raise


    # 4. E-posta alanını bekle ve doldur (E-posta seçeneğine tıkladıktan sonra formda beliren alan)
    print("Adım 4: E-posta alanının görünmesi bekleniyor ve dolduruluyor...")
    try:
        username_field = wait.until(
            EC.visibility_of_element_located((USERNAME_FIELD_LOCATOR_METHOD, USERNAME_FIELD_LOCATOR_VALUE))
        )
        print(f"E-posta alanına '{USERNAME}' yazılıyor...")
        username_field.send_keys(USERNAME)
        time.sleep(0.5) # Kısa bekleme
    except Exception as e:
        print(f"HATA: Adım 4 - E-posta alanı bulunamadı veya doldurulamadı. Locator'ı (USERNAME_FIELD_LOCATOR_VALUE: '{USERNAME_FIELD_LOCATOR_VALUE}') F12 ile kontrol edin. Hata Detayı: {e}")
        raise


    # 5. Şifre alanını bekle ve doldur
    print("Adım 5: Şifre alanının görünmesi bekleniyor ve dolduruluyor...")
    try:
        password_field = wait.until(
            EC.visibility_of_element_located((PASSWORD_FIELD_LOCATOR_METHOD, PASSWORD_FIELD_LOCATOR_VALUE))
        )
        print("Şifre alanına şifre yazılıyor...")
        password_field.send_keys(PASSWORD)
        time.sleep(0.5) # Kısa bekleme
    except Exception as e:
        print(f"HATA: Adım 5 - Şifre alanı bulunamadı veya doldurulamadı. Locator'ı (PASSWORD_FIELD_LOCATOR_VALUE: '{PASSWORD_FIELD_LOCATOR_VALUE}') F12 ile kontrol edin. Hata Detayı: {e}")
        raise


    # 6. Final Giriş Yap butonunu bekle ve tıkla (E-posta/Şifre formundaki buton)
    print("Adım 6: Final Giriş Yap butonunun tıklanabilir olması bekleniyor...")
    # LOCATOR ARTIK SİZİN F12'DEN BULDUĞUNUZ data-overflow-tooltip-text='Giriş' OLARAK AYARLANDI.
    try:
        final_login_button = wait.until(
            EC.element_to_be_clickable((FINAL_LOGIN_BUTTON_LOCATOR_METHOD, FINAL_LOGIN_BUTTON_LOCATOR_VALUE))
        )
        print("Final Giriş Yap butonuna tıklanıyor...")
        final_login_button.click()
    except Exception as e:
        print(f"HATA: Adım 6 - Final Giriş Yap butonu bulunamadı veya tıklanamadı. Locator'ı (FINAL_LOGIN_BUTTON_LOCATOR_VALUE: '{FINAL_LOGIN_BUTTON_LOCATOR_VALUE}') F12 ile kontrol edin. Hata Detayı: {e}")
        raise

    # --- Giriş Sonrası Adımlar ---

    # Girişin tamamlanmasını ve sayfanın yüklenmesini/yönlenmesini bekleyin
    print("Adım 7: Giriş sonrası sayfa bekleniyor (URL değişimi veya element görünürlüğü)...")
    try:
        wait.until(EC.url_changes(WEBSITE_URL)) # URL'nin başlangıç URL'sinden farklılaşmasını bekle
        # wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".header-user-menu__avatar"))) # Giriş sonrası element bekle (F12 ile doğrulayın!)
        # wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "[data-name='header-toolbar-user-menu']"))) # Kullanıcı ikonunun tekrar tıklanabilir olmasını bekle (giriş yaptıktan sonra değişebilir)
        # wait.until(EC.url_contains("/chart/")) # Eğer login sonrası grafik sayfasına yönleniyorsa (F12 ile doğrulayın!)

        print("Oturum başarıyla açıldı (bekleme adımı başarılı oldu).")
        time.sleep(3) # Bekleme

    except Exception as e:
        print(f"HATA: Adım 7 - Giriş sonrası sayfa beklenirken hata oluştu (Giriş başarısız olmuş olabilir mi?). Hata Detayı: {e}")
        # Bu adımda hata almak genellikle kullanıcı adı/şifrenin yanlış olduğu veya login butonuna tıklanamadığı anlamına gelir.
        raise

   # 8. Giriş yaptıktan sonraki "TAKİPÇİ" elementini bekle ve tıkla
    print("Adım 8: 'Takipçi' elementi bekleniyor...")
    # **İŞTE BURADAKİ LOCATOR SİZİN F12 ÇIKTINIZDAKİ aria-label="Takipçi" BİLGİSİNE GÖRE GÜNCELLENDİ!**
    # <button aria-label="Takipçi" ...> elementini hedefliyoruz.
    try:
        takipci_element = wait.until(
            EC.element_to_be_clickable((TAKIPCI_ELEMENT_LOCATOR_METHOD, TAKIPCI_ELEMENT_LOCATOR_VALUE))
        )
        print("Adım 8: 'Takipçi' elementine tıklanıyor...")
        takipci_element.click()

        print("Adım 8 Sonrası: Takipçi sayfası veya verileri bekleniyor...")
        # Takipçi sayfasına geçtikten sonra o sayfaya özgü bir elementi bekleyebilirsiniz.
        # wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, ".screener-table"))) # Tahmini takipçi tablosu locator'ı (F12 ile doğrulayın!)
        # wait.until(EC.url_contains("/markets/screener/")) # TradingView takipçi sayfasının URL'si olabilir (F12 ile doğrulayın!)
        time.sleep(5) # Bekleme

        print("Takipçi kısmına tıklandı ve beklendi.")

    except Exception as e:
        print(f"HATA: Adım 8 - 'Takipçi' elementi bulunamadı veya tıklanamadı. **Locator ('{TAKIPCI_ELEMENT_LOCATOR_VALUE}') F12 ile tekrar kontrol edin.** Hata Detayı: {e}")
        raise # Hatayı yakaladıktan sonra tekrar fırlat
finally:
    # Tarayıcıyı kapat
    if driver:
        print("Tarayıcı kapatılıyor.")
        driver.quit()

print("Bot işlemi tamamlandı.")