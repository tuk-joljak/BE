# 원티드 채용 공고 크롤러

졸업작품에서 사용한 Selenium 기반 채용 공고 수집 코드입니다.
로컬 `graduation-ai` 폴더의 Python 원본 4개를 2026-12-07에 추가했습니다. Python 코드의 동작은 변경하지 않았습니다.

## 파일 구성

| 파일 | 역할 |
| --- | --- |
| `jobposting.py` | 공고 목록의 제목·회사명·위치 HTML을 콘솔에 출력 |
| `jobposting2.py` | 포지션 상세·주요 업무·자격 요건 HTML을 콘솔에 출력 |
| `jobposting3.py` | 우대 사항·복지·채용 전형 HTML과 기술 스택을 콘솔에 출력 |
| `jobPostingFinal.py` | 공고 목록·상세 정보를 수집하고 회사 조회/생성 및 공고 저장 API 호출 |

각 파일은 독립적으로 실행하는 스크립트입니다. 앞의 세 파일은 확인용 출력이며 CSV나 JSON 파일을 생성하지 않습니다.
Final은 제목·회사·위치·주요 업무·자격 요건·우대 사항·기술 스택·채용 전형·이미지 URL을 서버로 전송합니다.

## 실행 준비

1. Python과 Google Chrome을 설치합니다.
2. `crawler` 폴더에서 가상환경을 만들고 의존성을 설치합니다.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

3. 설치된 Chrome 버전에 맞는 ChromeDriver를 별도로 준비합니다. 실행 파일은 저장소에 포함하지 않습니다.
4. 실행할 Python 파일의 드라이버 경로를 자신의 환경에 맞게 수정합니다.
   - `jobposting.py`, `jobposting2.py`, `jobposting3.py`: `Service(...)`에 지정된 경로
   - `jobPostingFinal.py`: `CHROMEDRIVER_PATH` (원본에는 `chromedriver-win64`가 두 번 중첩된 경로가 지정되어 있습니다.)
5. Final을 실행하려면 DB와 Spring Boot 백엔드를 먼저 실행합니다. 기본 API 주소는 `http://localhost:8080`이며, 다른 주소에서는 Final 상단의 API 상수 3개를 수정합니다.

## 실행

목록 추출 결과만 확인:

```powershell
.\.venv\Scripts\python.exe jobposting.py
```

상세 수집 및 백엔드 저장:

```powershell
.\.venv\Scripts\python.exe jobPostingFinal.py
```

Final은 아래 API로 실제 데이터를 저장하므로 실행 전에 연결할 DB를 확인하세요.

- `GET /company/search?name=...`: 회사 ID 조회
- `POST /company`: 회사 생성
- `POST /job/posting`: 채용 공고 저장

## 확인 범위와 제한

- 이번 추가에서는 Python 파일 4개의 구문 검사를 통과했습니다. 실사이트 수집 및 DB 저장은 실행하지 않았습니다.
- 기존 개발 당시의 CSS 선택자와 URL을 유지하므로, 현재 원티드 페이지 구조가 바뀌었다면 선택자 수정이 필요합니다.
- 목록 스크롤은 최대 7회로 제한되어 전체 공고 수집을 보장하지 않습니다.
- Final에는 공고 중복 검사 로직이 없으므로 반복 실행 시 중복 저장될 수 있습니다.
- 원본 의존성 버전 기록이 없어 `requirements.txt`는 직접 사용하는 패키지 이름만 명시했습니다.
