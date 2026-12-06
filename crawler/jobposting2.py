# 채용상세정보 : 포지션 상세, 주요 업무, 자격 요건
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import random

# ✅ ChromeDriver 설정 (웹 브라우저 창이 열리지 않도록 설정)
service = Service("C:/Users/taegeon/graduation-ai/chromedriver-win64/chromedriver.exe")

options = webdriver.ChromeOptions()
options.add_argument("--headless=new")  # ✅ 최신 Headless 모드 적용
options.add_argument("window-size=1200x800")
options.add_argument("--disable-gpu")
options.add_argument("--disable-blink-features=AutomationControlled")
options.add_argument("--disable-dev-shm-usage")
options.add_argument("--no-sandbox")
options.add_argument("--log-level=3")  # ✅ 불필요한 로그 제거
options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

driver = webdriver.Chrome(service=service, options=options)
driver.set_page_load_timeout(120)  # ✅ 페이지 로드 타임아웃 설정 (120초)

try:
    url = 'https://www.wanted.co.kr/wdlist/518/678?country=kr&job_sort=job.latest_order&years=-1&locations=all'
    driver.get(url)

    # ✅ 페이지 완전히 로드될 때까지 대기
    WebDriverWait(driver, 120).until(lambda d: d.execute_script("return document.readyState") == "complete")
    
    time.sleep(random.uniform(5, 10))  # ✅ 추가 대기 (사이트 안정화)

    # ✅ 스크롤 다운 (더 많은 공고 로드)
    last_height = driver.execute_script("return document.body.scrollHeight")
    for _ in range(7):
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(random.uniform(2, 5))  # ✅ 랜덤 대기 추가
        new_height = driver.execute_script("return document.body.scrollHeight")
        if new_height == last_height:
            break
        last_height = new_height

    # ✅ 채용 공고 목록 가져오기
    job_cards = WebDriverWait(driver, 60).until(
        EC.presence_of_all_elements_located((By.CSS_SELECTOR, "div[data-cy='job-card']"))
    )

    print(f"총 {len(job_cards)}개의 채용 공고를 찾았습니다.\n")

    jobs = []

    # ✅ 채용 정보 수집
    for job_card in job_cards:
        try:
            title_element = job_card.find_element(By.CSS_SELECTOR, "span[class*='JobCard_JobCard__body__position']")
            title = title_element.text

            company_name_element = job_card.find_element(By.CSS_SELECTOR, "span[class*='CompanyNameWithLocationPeriod_CompanyNameWithLocationPeriod__company']")
            company_name = company_name_element.text

            location_element = job_card.find_element(By.CSS_SELECTOR, "span[class*='CompanyNameWithLocationPeriod_CompanyNameWithLocationPeriod__location']")
            location = location_element.text

            detail_link = job_card.find_element(By.TAG_NAME, "a").get_attribute("href")

            jobs.append((title, company_name, location, detail_link))
        except Exception as e:
            print(f"🔴 공고 정보 추출 중 오류 발생: {e}")

    # ✅ 각 공고의 세부 페이지로 이동하여 추가 정보 수집
    for title, company_name, location, detail_link in jobs:
        driver.get(detail_link)
        time.sleep(random.uniform(5, 10))  # ✅ 랜덤 대기

        try:
            # ✅ 상세 페이지 로드 확인
            WebDriverWait(driver, 60).until(
                lambda d: d.execute_script("return document.readyState") == "complete"
            )

            # ✅ 데이터 저장을 위한 딕셔너리 (HTML 포함)
            job_info = {
                "포지션 상세": "-",
                "주요 업무": "-",
                "자격 요건": "-"
            }

            # ✅ "포지션 상세" 가져오기 (HTML 태그 포함)
            try:
                position_section = driver.find_element(By.XPATH, "//h2[contains(text(), '포지션 상세')]/following-sibling::div")
                job_info["포지션 상세"] = position_section.get_attribute("outerHTML")
            except:
                pass

            # ✅ '주요 업무', '자격 요건' 가져오기 (HTML 태그 포함)
            sections = driver.find_elements(By.CSS_SELECTOR, "div[class*='JobDescription_JobDescription__paragraph__Lhegj']")
            
            for section in sections:
                try:
                    title_element = section.find_element(By.CSS_SELECTOR, "h3[class*='wds-1y0suvb']")
                    section_title = title_element.text.strip()

                    # ✅ HTML 태그 포함하여 데이터 가져오기
                    section_description = section.get_attribute("outerHTML")

                    if "주요업무" in section_title:
                        job_info["주요 업무"] = section_description
                    elif "자격요건" in section_title:
                        job_info["자격 요건"] = section_description
                except:
                    pass

        except Exception:
            pass

        print(f"\n🔹 [공고 정보] {title} - {company_name}")
        for key, value in job_info.items():
            print(f"{key}: {value}")  # ✅ 500자 제한 없이 전체 출력

except Exception as e:
    print(f"❌ 크롤링 중 오류 발생: {e}")

finally:
    driver.quit()
