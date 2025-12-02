# 금융 뉴스 검색기 PJT

## 📚 목차

1. [개요](#-개요)
2. [기술 스택](#-기술-스택)
3. [시스템 설계](#-시스템-설계)
   * [아키텍처](#31-아키텍처-개요)
   * [모델 설계](#32-모델-설계)
   * [URL 설계](#33-url-설계)
4. [기능 흐름](#-기능-흐름)
5. [개발 과정 중 이슈 & 해결](#-개발-과정-중-이슈--해결)
6. [프로젝트 실행 방법](#-프로젝트-실행-방법)
7. [API 명세](#-api-명세)
8. [폴더 구조](#-폴더-구조)
9. [데이터베이스 스키마](#-데이터베이스-스키마)
10. [한계점 & 개선 방향](#-한계점--개선-방향)
11. [프로젝트 회고](#-프로젝트-회고)

---

# 📌 개요

### 📅 진행일자

> **2025.11.28(금) ~ 2025.11.30(일)**

### 🎯 프로젝트 목표

* Django REST Framework로 **외부 뉴스 API(Naver News)** 데이터를 수집한다.
* 가져온 데이터를 **DB에 저장**하고 재활용 구조를 만든다.
* 프론트엔드에서는 axios로 **비동기 렌더링**을 수행한다.
* 사용자의 **북마크 상태를 실시간 반영**하는 인터랙션을 구현한다.

### 🔧 사전 준비 사항

`.env` 파일을 프로젝트 root 경로에 생성 후 아래와 같이 작성:

```bash
NAVER_CLIENT_ID="본인 Client ID"
NAVER_CLIENT_SECRET="본인 Client Secret"
```

※ 발급 방법은 `docs/09-pjt-명세서.pdf` 참고

---

# 🛠 기술 스택

| 영역      | 기술                                   | 비고           |
| -------- | --------------------------------------| -------------- |
| Backend  | Python, Django, Django REST Framework | API 서버        |
| Frontend | HTML, CSS, JavaScript, Axios          | 비동기 요청 중심 |
| Database | SQLite3                               | 개발환경 기본    |
| Infra    | Naver Open API                        | 뉴스 검색       |
| 기타      | dotenv, django-cors-headers           | 환경변수, CORS 처리 |

---

# 🏗 시스템 설계

## 3.1 아키텍처 개요

```
Frontend(axios)  →  Django DRF API  →  NAVER NEWS API
                           ↓
                      Local DB 저장
```
- 아키텍처 다이어그램
   * "누가 누구와 통신하는지", "경계가 어디인지"를 보여주는 게 목적
- BFF(Backend For Frontend)
  * 우리 프로젝트에서 프론트는 Django만 바라보고,
  * Django는 외부(Naver) + 내부(Local DB)를 동시에 사용해서 응답을 만들어 준다.
  * 이렇게 프론트 대신 외부 API를 호출해주고,
  * 프론트가 쓰기 편한 형태로 응답을 "조합/정제"해주는 백엔드를 BFF라 부른다.
---

## 3.2 모델 설계

### ● News Model

| 필드            | 타입            | 설명               |
| ------------- | ------------- | ---------------- |
| id            | AutoField     | PK               |
| title         | CharField     | 뉴스 제목            |
| link          | URLField      | 원본 링크            |
| pub_date      | DateTimeField | 발행일              |
| description   | TextField     | 본문 요약            |
| is_bookmarked | BooleanField  | 단일 사용자 기준 북마크 상태 |

---

### ● UserBookmark Model 분리 여부

**다음 조건이면 Bookmark를 모델로 분리하는 것이 좋다.**

* ✔ 다중 사용자 시스템(사용자마다 북마크가 다름)
* ✔ 북마크에 timestamp, 메모, 카테고리 등 추가 정보가 필요
* ✔ 단일 책임 원칙(SRP)을 지키고 싶을 때

→ **이번 PJT는 단일 사용자 + 단순 토글 형태이므로 News 모델에 Boolean 필드만으로 충분함.**

---

## 3.3 URL 설계

| URL                        | Method | 설명                           |
| -------------------------- | ------ | ---------------------------- |
| `/api/news/`               | GET    | 저장된 뉴스 전체 조회                 |
| `/api/news/search/`        | POST   | NAVER API 요청 → DB 저장 → 결과 반환 |
| `/api/news/<pk>/bookmark/` | POST   | 북마크 상태 변경                    |

---

# 🔄 기능 흐름

## 4.1 뉴스 검색 흐름

1. 사용자가 검색어 입력
2. axios로 `/api/news/search/` 요청
3. DRF에서 NAVER API 호출
4. 응답 데이터를 가공 후 DB 저장
5. 저장된 데이터 리스트 반환
6. 프론트에서 카드 UI로 렌더링

---

## 4.2 북마크 흐름

1. 사용자가 뉴스 카드 ‘북마크’ 클릭
2. axios로 `/api/news/<pk>/bookmark/` 전송
3. DRF에서 Boolean 상태 토글
4. 변경된 상태를 즉시 리턴
5. 프론트에서 UI 변경(채워진 별/빈 별)

---

# 🪛 개발 과정 중 이슈 & 해결

## ✔ CORS 문제

프론트(3000) ↔ 백엔드(8000) 포트 다를 때 발생
→ `django-cors-headers`로 해결

```bash
pip install django-cors-headers
```

`settings.py`:

```python
INSTALLED_APPS = [
    ...
    'corsheaders',
]

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    ...
]

CORS_ALLOW_ALL_ORIGINS = True  # 개발 환경 기준
```

---

# ▶ 프로젝트 실행 방법

## 1. 가상환경 생성

```bash
python -m venv venv
source venv/Scripts/activate   # Windows
```

## 2. 패키지 설치

```bash
pip install -r requirements.txt
```

## 3. .env 생성

위에서 안내한 KEY 삽입

## 4. 서버 실행

```bash
python manage.py runserver
```

---

# 📡 API 명세

## ● POST /api/news/search/

| 파라미터  | 타입     | 설명  |
| ----- | ------ | --- |
| title | string | 검색어 |

### 응답

```json
[
  {
    "id": 1,
    "title": "뉴스 제목",
    "link": "https://naver.com/...",
    "is_bookmarked": false
  }
]
```

---

## ● POST /api/news/{pk}/bookmark/

### 응답

```json
{
  "id": 1,
  "is_bookmarked": true
}
```

---

# 📁 폴더 구조

```
project/
 ├─ backend/
 │   ├─ news-hub/
 │   ├─ manage.py
 │   └─ news/
 │       ├─ models.py
 │       ├─ serializers.py
 │       ├─ views.py
 │       └─ urls.py
 ├─ frontend/
 │   ├─ index.html
 │   ├─ main.js
 │   └─ style.css
 
 └─ .env
```

---

# 🗄 데이터베이스 스키마 (ERD)

```
 News
 ├─ id (PK)
 ├─ title
 ├─ link
 ├─ pub_date
 ├─ description
 └─ is_bookmarked (bool)
```

---

# 🔍 개선 방향

### 🚀 개선 방향

1. **API 캐싱 레이어 추가 (Redis 권장)**
2. **검색 결과 pagination 구현**
3. **User 모델 + JWT 인증 도입**
4. **뉴스 스크래핑 크론잡 도입 → 최신 뉴스 자동 수집**
5. **Elasticsearch 기반 검색 고도화**

---

# 📝 프로젝트 회고

## 👤 강동휘

* 1
* 2
* 3

## 👤 김동언

* 1
* 2
* 3

---
