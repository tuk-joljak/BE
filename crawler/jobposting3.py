#채용상세정보 : 우대 사항, 혜택 및 복지, 채용 전형, 기술 스택 • 툴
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

            # ✅ "상세 정보 더보기" 버튼 클릭 (클릭 가능할 때만)
            try:
                more_info_button = WebDriverWait(driver, 5).until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, "button[class*='Button_Button__root']"))
                )
                driver.execute_script("arguments[0].click();", more_info_button)  # ✅ JS로 클릭
                time.sleep(3)  # ✅ 클릭 후 대기
            except:
                pass  # ✅ 버튼이 없을 수도 있음

            # ✅ 데이터 저장을 위한 딕셔너리 (HTML 포함)
            job_info = {
                "우대 사항": "-",
                "혜택 및 복지": "-",
                "채용 전형": "-",
                "기술 스택 • 툴": "-"
            }

            # ✅ "우대 사항", "혜택 및 복지", "채용 전형" 가져오기 (HTML 태그 포함)
            sections = driver.find_elements(By.XPATH, "//div[contains(@class, 'JobDescription_JobDescription__paragraph__')]")
            
            for section in sections:
                try:
                    title_element = section.find_element(By.TAG_NAME, "h3")
                    section_title = title_element.text.strip()

                    # ✅ HTML 태그 포함하여 데이터 가져오기
                    section_description = section.get_attribute("outerHTML")

                    if "우대사항" in section_title:
                        job_info["우대 사항"] = section_description
                    elif "혜택 및 복지" in section_title:
                        job_info["혜택 및 복지"] = section_description
                    elif "채용 전형" in section_title:
                        job_info["채용 전형"] = section_description
                except:
                    pass

            # ✅ "기술 스택 • 툴" 가져오기 (HTML 제거 후 텍스트만 출력)
            try:
                tech_stack_section = driver.find_element(By.XPATH, "//article[contains(@class, 'JobSkillTags_JobSkillTags__')]")
                tech_stack_items = tech_stack_section.find_elements(By.TAG_NAME, "li")

                tech_stack_texts = [item.text.strip() for item in tech_stack_items if item.text.strip()]
                job_info["기술 스택 • 툴"] = ", ".join(tech_stack_texts) if tech_stack_texts else "-"
            except:
                pass  # ✅ 데이터가 없으면 "-" 유지

        except Exception:
            pass

        print(f"\n🔹 [공고 정보] {title} - {company_name}")
        for key, value in job_info.items():
            print(f"{key}: {value}")  # ✅ 500자 제한 없이 전체 출력

except Exception as e:
    print(f"❌ 크롤링 중 오류 발생: {e}")

finally:
    driver.quit()
