import time
import random
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException, TimeoutException, ElementClickInterceptedException, ElementNotInteractableException
from selenium.webdriver.chrome.options import Options

def scroll_to_bottom(driver, element):
    """Verilen elementi en alta kaydırır."""
    driver.execute_script("arguments[0].scrollTop = arguments[0].scrollHeight", element)
    time.sleep(2)

def send_message(driver, follower_username):
    """Takipçiye mesaj gönder."""
    try:
        # Profil URL'sini oluştur
        profile_url = f"https://www.instagram.com/{follower_username}/"
        driver.get(profile_url)
        time.sleep(3)

        # Mesaj gönderme butonunu bul ve tıkla
        message_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, '//button[text()="Mesaj Gönder"]'))
        )
        message_button.click()
        time.sleep(3)

        # Mesajı yaz ve gönder
        text_area = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.TAG_NAME, "textarea"))
        )
        text_area.send_keys("Merhaba Reelslerimi Beğenebilir Misinizzz")
        text_area.send_keys(Keys.RETURN)
        time.sleep(random.uniform(180, 300))

    except (NoSuchElementException, ElementClickInterceptedException, ElementNotInteractableException, TimeoutException) as e:
        print(f"Mesaj göndermede hata: {follower_username} için {e}")

def run_instagram_bot():
    """Instagram botunu çalıştır."""
    # Tarayıcı ayarlarını yapılandır
    options = Options()
    options.add_argument("--start-maximized")
    driver = webdriver.Chrome(options=options)

    try:
        # Instagram giriş sayfasına git
        driver.get("https://www.instagram.com")
        time.sleep(5)

        # Kullanıcı adı ve şifreyle giriş yap
        username_input = WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.NAME, "username"))
        )
        password_input = WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.NAME, "password"))
        )

        username_input.send_keys(USERNAME)
        password_input.send_keys(PASSWORD)
        password_input.send_keys(Keys.RETURN)
        time.sleep(5)

        # Profil sayfasına git
        profile_url = f"https://www.instagram.com/{USERNAME}/"
        driver.get(profile_url)
        time.sleep(5)

        # Takipçiler popup'ını aç
        followers_button = WebDriverWait(driver, 20).until(
            EC.element_to_be_clickable((By.XPATH, '//a[contains(@href, "/followers/")]'))
        )
        followers_button.click()
        time.sleep(5)

        # Takipçiler popup'ını bul
        followers_popup = WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.XPATH, '//div[@role="dialog"]/div/div[2]'))
        )

        # Listeyi tamamen kaydır ve takipçileri topla
        followers = []
        last_height = driver.execute_script("return arguments[0].scrollHeight", followers_popup)
        while True:
            try:
                followers_elements = followers_popup.find_elements(By.CSS_SELECTOR, 'a.FPmhX')
                for element in followers_elements:
                    if element.text not in followers:
                        followers.append(element.text)
                scroll_to_bottom(driver, followers_popup)
                new_height = driver.execute_script("return arguments[0].scrollHeight", followers_popup)
                if new_height == last_height:
                    break
                last_height = new_height
            except NoSuchElementException:
                print("Yeni takipçi bulunamadı.")
                break
            except Exception as e:
                print("Kaydırma işleminde hata:", e)
                break

        print(f"Takipçiler: {followers}")

        # Son 5 takipçiye mesaj gönder
        for follower in followers[-5:]:
            send_message(driver, follower)

    finally:
        # Tarayıcıyı kapat
        print("İşlem tamamlandı!")
        driver.quit()

# Kullanıcı bilgileri ve mesajınızı burada belirtin
USERNAME = "tambenliktr"
PASSWORD = "galaman12"

run_instagram_bot()
