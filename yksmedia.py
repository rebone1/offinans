import os
import undetected_chromedriver as uc
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException, TimeoutException
import time

options = uc.ChromeOptions()
options.binary_location = "C:/Program Files/Google/Chrome/Application/chrome.exe"
options.add_argument("--autoplay-policy=no-user-gesture-required")
driver = uc.Chrome(options=options)

# Likes ve comments değerleri burada tanımlandı
likes = 100  # Beğeni sayısı eşiği
comments = 0  # Yorum sayısı eşiği

def convert_str_to_number(x):
    total_stars = 0
    num_map = {'K': 1000, 'M': 1000000, 'B': 1000000000}
    if x.isdigit():
        total_stars = int(x)
    else:
        if len(x) > 1:
            total_stars = float(x[:-1]) * num_map.get(x[-1].upper(), 1)
    return int(total_stars)


def scroll_to_bottom(driver):
    time.sleep(3)
    driver.execute_script((
        "var scrollingElement = (document.scrollingElement ||"
        " document.body);scrollingElement.scrollTop ="
        " scrollingElement.scrollHeight;"))


class TiktokBot(BaseException):
    def get_like_and_comment_from_user(ran, username, chatid):
        driver.get("https://www.tiktok.com/@"+username)
        for i in range(3):
            scroll_to_bottom(driver)

        delay = 15
        videourls = []
        if not os.path.exists("oldlinks"):
            os.mkdir("oldlinks")
        oldlink_path = f"oldlinks/old_links-{chatid}.txt"
        old_links = open(oldlink_path, "a+")
        link_count = 0
        i = 1
        while link_count < int(ran):
            try:
                element = WebDriverWait(driver, delay).until(EC.presence_of_element_located(
                    (By.XPATH, f'//*[@id="main-content-challenge"]/div/div[2]/div/div[{i}]/div[1]/div/div/a/div/div[1]/div/span/picture/img')))

                driver.execute_script("arguments[0].click()", element)
                url = driver.current_url
                with open(oldlink_path, "r") as f:
                    cont = f.read()
                    if url in cont:
                        print(f"{i} failed ")
                        time.sleep(3)
                        i += 1
                    else:
                        likes_count = convert_str_to_number(driver.find_element(
                            By.XPATH, '//*[@id="app"]/div[2]/div[4]/div/div[2]/div[2]/div/div[1]/div[1]/button[1]/strong').text)
                        comments_count = convert_str_to_number(driver.find_element(
                            By.XPATH, '//*[@id="app"]/div[2]/div[4]/div/div[2]/div[2]/div/div[1]/div[1]/button[2]/strong').text)

                        if (likes_count > likes and comments_count > comments):
                            videourls.append(url)
                            old_links.write(url+"\n")
                            print(f"link count = {link_count} and i {i} success")
                            link_count += 1
                            i += 1
                        else:
                            print("Failed comment or like is not fit ")
                            print(f"{comments} {likes}")
                            i += 1
                        time.sleep(7)

            except NoSuchElementException:
                print("NoSuchElementException")
                print(f"i value = {i}")
                time.sleep(10)
                driver.get("https://www.tiktok.com/@"+username)
                for i in range(5):
                    scroll_to_bottom(driver)
                i += 1

            except TimeoutException:
                print("TimeoutException")
                print(f"i value = {i}")
                time.sleep(10)
                driver.get("https://www.tiktok.com/@"+username)
                for i in range(5):
                    scroll_to_bottom(driver)
                i += 1

            except Exception as e:
                print(e)
                print(f"i value = {i}")
                time.sleep(10)
                driver.get("https://www.tiktok.com/@"+username)
                for i in range(5):
                    scroll_to_bottom(driver)
                i += 1

        old_links.close()
        driver.get("https://google.com")
        return videourls
