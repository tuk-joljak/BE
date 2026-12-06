import time
import random
import requests
import uuid
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# ✅ ChromeDriver 설정
CHROMEDRIVER_PATH = "C:/Users/taegeon/graduation-ai/chromedriver-win64/chromedriver-win64/chromedriver.exe"

options = webdriver.ChromeOptions()
options.add_argument("--headless=new")
options.add_argument("window-size=1200x800")
options.add_argument("--disable-gpu")
options.add_argument("--disable-blink-features=AutomationControlled")
options.add_argument("--disable-dev-shm-usage")
options.add_argument("--no-sandbox")
options.add_argument("--log-level=3")
options.add_argument(
    "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)

driver = webdriver.Chrome(service=Service(CHROMEDRIVER_PATH), options=options)
driver.set_page_load_timeout(120)

# ✅ Spring Boot API URL
JOB_POSTING_API = "http://localhost:8080/job/posting"
COMPANY_SEARCH_API = "http://localhost:8080/company/search"
COMPANY_CREATE_API = "http://localhost:8080/company"

# ✅ 크롤링할 URL
URL = "https://www.wanted.co.kr/wdlist/518/678?country=kr&job_sort=job.latest_order&years=-1&locations=all"

def get_or_create_company(company_name):
    try:
        response = requests.get(COMPANY_SEARCH_API, params={"name": company_name})
        if response.status_code == 200:
            data = response.json()
            if data["success"]:
                return data["companyId"]

        print(f"🔹 새로운 회사 생성: {company_name}")
        create_response = requests.post(COMPANY_CREATE_API, json={"companyName": company_name})
        if create_response.status_code == 200:
            return create_response.json()["companyId"]

    except Exception as e:
        print(f"❌ 회사 ID 조회/생성 실패: {e}")
    
    return None

try:
    print("🔹 웹페이지 접속 중...")
    driver.get(URL)
    WebDriverWait(driver, 120).until(lambda d: d.execute_script("return document.readyState") == "complete")
    print("✅ 페이지 로드 완료")

    last_height = driver.execute_script("return document.body.scrollHeight")
    for _ in range(7):
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(random.uniform(2, 5))
        new_height = driver.execute_script("return document.body.scrollHeight")
        if new_height == last_height:
            break
        last_height = new_height

    print("🔹 채용 공고 가져오는 중...")
    job_cards = WebDriverWait(driver, 60).until(
        EC.presence_of_all_elements_located((By.CSS_SELECTOR, "div[data-cy='job-card']"))
    )
    print(f"✅ 총 {len(job_cards)}개의 채용 공고를 찾았습니다.\n")

    jobs = []

    for job_card in job_cards:
        try:
            title = job_card.find_element(By.CSS_SELECTOR, "span[class*='JobCard_JobCard__body__position']").text
            company_name = job_card.find_element(By.CSS_SELECTOR, "span[class*='CompanyNameWithLocationPeriod_CompanyNameWithLocationPeriod__company']").text
            location = job_card.find_element(By.CSS_SELECTOR, "span[class*='CompanyNameWithLocationPeriod_CompanyNameWithLocationPeriod__location']").text
            detail_link = job_card.find_element(By.TAG_NAME, "a").get_attribute("href")

            # ✅ 이미지 URL 추출
            try:
                img_element = job_card.find_element(By.CSS_SELECTOR, "img")
                image_url = img_element.get_attribute("src")
            except:
                image_url = "-"

            jobs.append({
                "title": title,
                "company_name": company_name,
                "location": location,
                "detail_link": detail_link,
                "image_url": image_url  # ✅ 여기에 추가됨
            })
        except Exception as e:
            print(f"🔴 공고 정보 추출 중 오류 발생: {e}")

    for job in jobs:
        driver.get(job["detail_link"])
        time.sleep(random.uniform(5, 10))

        job_info = {
            "포지션 상세": "-",
            "주요 업무": "-",
            "자격 요건": "-",
            "우대 사항": "-",
            "혜택 및 복지": "-",
            "채용 전형": "-",
            "기술 스택 • 툴": "-"
        }

        try:
            sections = driver.find_elements(By.XPATH, "//div[contains(@class, 'JobDescription_JobDescription__paragraph__')]")
            for section in sections:
                try:
                    title_element = section.find_element(By.TAG_NAME, "h3")
                    section_title = title_element.text.strip()
                    section_description = section.text.strip()

                    if "주요업무" in section_title:
                        job_info["주요 업무"] = section_description
                    elif "자격요건" in section_title:
                        job_info["자격 요건"] = section_description
                    elif "우대사항" in section_title:
                        job_info["우대 사항"] = section_description
                    elif "혜택 및 복지" in section_title:
                        job_info["혜택 및 복지"] = section_description
                    elif "채용 전형" in section_title:
                        job_info["채용 전형"] = section_description
                except:
                    pass

            try:
                tech_stack_section = driver.find_element(By.XPATH, "//article[contains(@class, 'JobSkillTags_JobSkillTags__')]")
                tech_stack_items = tech_stack_section.find_elements(By.TAG_NAME, "li")
                tech_stack_texts = [item.text.strip() for item in tech_stack_items if item.text.strip()]
                job_info["기술 스택 • 툴"] = ", ".join(tech_stack_texts) if tech_stack_texts else "-"
            except:
                pass

            company_id = get_or_create_company(job["company_name"])
            time.sleep(0.2)
            if company_id is None:
                print(f"❌ 회사 ID 찾기 실패: {job['company_name']}")
                continue

            # ✅ imageUrl 포함하여 POST 요청 보내기
            data = {
                "companyId": company_id,
                "companyName": job["company_name"],
                "title": job["title"],
                "location": job["location"],
                "task": job_info["주요 업무"],
                "qualification": job_info["자격 요건"],
                "preference": job_info["우대 사항"],
                "stack": job_info["기술 스택 • 툴"],
                "hiringProcess": job_info["채용 전형"],
                "imageUrl": job["image_url"]  # ✅ 추가됨
            }

            response = requests.post(JOB_POSTING_API, json=data)

            if response.status_code == 201:
                print(f"✅ 공고 저장 성공: {job['title']} - {job['company_name']}")
            else:
                print(f"❌ 공고 저장 실패: {job['title']} - {job['company_name']} | 응답 코드: {response.status_code}")

        except Exception as e:
            print(f"❌ 상세 공고 크롤링 오류: {e}")

except Exception as e:
    print(f"❌ 크롤링 중 오류 발생: {e}")

finally:
    driver.quit()
    print("🔹 크롤링 종료")
