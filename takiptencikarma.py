import time
import traceback
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
#python "C:\Users\Lenovo\Desktop\test\Python\takiptencikarma.py"
# Kullanıcı adı ve şifre bilgilerinizi girin
USERNAME = "tambenliktr"
PASSWORD = "galaman12"

def scroll_popup(popup, sleep_time=2):
    driver.execute_script("arguments[0].scrollTop = arguments[0].scrollHeight", popup)
    time.sleep(sleep_time)

def run_instagram_script():
    # ChromeDriver başlat
    driver = webdriver.Chrome()

    try:
        # Instagram'a git
        driver.get("https://www.instagram.com")
        time.sleep(5)

        # Kullanıcı adı ve şifre ile giriş yap
        username_input = WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.NAME, "username"))
        )
        password_input = driver.find_element(By.NAME, "password")

        username_input.send_keys(USERNAME)
        password_input.send_keys(PASSWORD)
        password_input.send_keys(Keys.RETURN)
        time.sleep(5)

        # Profil sayfasına git
        print("Profil sayfasına gidiliyor...")
        driver.get(f"https://www.instagram.com/{USERNAME}/")
        time.sleep(5)

        # Takip edilenlere tıkla
        following_button = WebDriverWait(driver, 20).until(
            EC.element_to_be_clickable((By.XPATH, '//a[contains(@href, "/following/")]'))
        )
        following_button.click()
        time.sleep(5)

        # Takip edilenler penceresini bul
        following_popup = WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.XPATH, '//div[@role="dialog"]/div/div[2]'))
        )

        count = 0
        max_unfollows = 12

        while True:
            buttons = following_popup.find_elements(By.CSS_SELECTOR, 'button')

            for btn in buttons:
                if btn.text == "Takiptesin":
                    try:
                        WebDriverWait(driver, 10).until(EC.element_to_be_clickable(btn)).click()
                        unfollow_button = WebDriverWait(driver, 10).until(
                            EC.element_to_be_clickable((By.XPATH, '//button[contains(text(), "Takibi Bırak")]'))
                        )
                        unfollow_button.click()
                        count += 1
                        print(f"{count} kişi takipten çıkarıldı.")

                        time.sleep(20)  # Her işlem arasında 20 saniye bekleme

                        # Eğer 12 kişi takipten çıkarıldıysa, 10 dakika bekle
                        if count >= max_unfollows:
                            print("12 kişi takipten çıkarıldı, 10 dakika bekleniyor...")
                            time.sleep(600)  # 10 dakika bekle
                            count = 0  # Sayaç sıfırlanıyor
                            break  # Döngüyü sonlandırarak programı tekrar başlatıyoruz

                    except Exception as e:
                        print("Hata oluştu:", e)

            # Pencereyi aşağı kaydır
            last_height = driver.execute_script("return arguments[0].scrollTop", following_popup)
            scroll_popup(following_popup)
            new_height = driver.execute_script("return arguments[0].scrollTop", following_popup)

            if last_height == new_height:
                print("Pencere daha fazla kaydırılamıyor. Takipten çıkarma işlemi tamamlanmış olabilir.")
                break

    except Exception as e:
        print(f"Hata oluştu, hata detayları: {e}")
        print("Program yeniden başlatılıyor...")

    finally:
        driver.quit()

# Ana döngü: Hata durumunda program tekrar başlatılacak
while True:
    run_instagram_script()
    time.sleep(5)  # Bir sonraki çalıştırmadan önce biraz bekleyebilirsiniz
