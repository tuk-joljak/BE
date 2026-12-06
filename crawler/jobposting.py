# 채용 공고 목록 
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

# ✅ ChromeDriver 경로 설정
service = Service("C:/Users/taegeon/graduation-ai/chromedriver-win64/chromedriver.exe")

# ✅ Chrome 옵션 설정
options = webdriver.ChromeOptions()
options.add_argument('--headless')  # GUI 없이 실행
options.add_argument('--disable-gpu')
options.add_argument('window-size=1200x800')
options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

# ✅ WebDriver 실행
driver = webdriver.Chrome(service=service, options=options)

try:
    url = 'https://www.wanted.co.kr/wdlist/518/678?country=kr&job_sort=job.latest_order&years=-1&locations=all'
    driver.get(url)

    # ✅ 페이지 로드 대기
    time.sleep(5)

    # ✅ 스크롤 다운 (더 많은 공고 로드)
    last_height = driver.execute_script("return document.body.scrollHeight")
    
    for _ in range(7):
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(3)
        new_height = driver.execute_script("return document.body.scrollHeight")
        if new_height == last_height:
            break
        last_height = new_height

    # ✅ 최신 HTML 구조 반영한 요소 찾기
    wait = WebDriverWait(driver, 20, poll_frequency=1)
    
    # ✅ 채용 공고 데이터 추출
    job_cards = wait.until(EC.presence_of_all_elements_located((By.XPATH, "//div[span[contains(@class, 'JobCard_JobCard__body__position__')]]")))

    print(f"총 {len(job_cards)}개의 채용 공고를 찾았습니다.")

    # ✅ 채용 정보 수집 (HTML 포함)
    for job_card in job_cards:
        try:
            # ✅ 제목 추출 (HTML 태그 포함)
            title_html = job_card.find_element(By.XPATH, ".//span[contains(@class, 'JobCard_JobCard__body__position__')]").get_attribute("outerHTML")

            # ✅ 회사명 추출 (HTML 태그 포함)
            company_name_html = job_card.find_element(By.XPATH, ".//span[contains(@class, 'CompanyNameWithLocationPeriod_CompanyNameWithLocationPeriod__company__')]").get_attribute("outerHTML")

            # ✅ 근무 위치 및 경력 추출 (HTML 태그 포함)
            location_html = job_card.find_element(By.XPATH, ".//span[contains(@class, 'CompanyNameWithLocationPeriod_CompanyNameWithLocationPeriod__location__')]").get_attribute("outerHTML")
            
            print(f'Job Title: {title_html}')
            print(f'Company: {company_name_html}')
            print(f'Location: {location_html}\n')
        except Exception as e:
            print(f"데이터 추출 중 오류 발생: {e}")

finally:
    driver.quit()
