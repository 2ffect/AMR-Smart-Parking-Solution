# SSAFY 13th AIoT Project


<!-- no toc -->
# <img src="#" alt="logo" width="100" style="vertical-align: middle;" /> <span style="font-size: 2.5rem; vertical-align: middle;">프로젝트 명</span>

프로젝트 설명
@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@

---
<!-- no toc -->
### 목차
1. [팀원 정보 및 업무 분담 내역](#팀원-정보-및-업무-분담-내역)
2. [@@@ 프로젝트 개요](#프로젝트-개요)
3. [프로젝트 기술 정보](#프로젝트-기술-정보)
4. [디자인 목업 및 데이터 베이스 모델링(ERD)](#디자인-목업-및-데이터-베이스-모델링erd)
5. [@@@ 알고리즘에 대한 기술적 설명](#ai-및-알고리즘에-대한-기술적-설명)
6. [서비스 대표 기능들에 대한 설명](#서비스-대표-기능들에-대한-설명)
7. [기타](#기타)

<br>

## 팀원 정보 및 업무 분담 내역
- 프로젝트 기간 : 2025/7/14 ~ 2025/8/22 (약 40일)

| 이름         | 역할                                                                                                                          |
|--------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| 김석현 (팀장) | **Embedded** / **H/W 제어 및 설계** |
| 김재희 (팀원) | **FullStack** / **AI** |
| 이승원 (팀원) | **Embedded** |
| 백민재 (팀원) | **Embedded** / **H/W 제어 및 설계** |
| 김서현 (팀원) | **AI** / **FullStack** |
| 구동우 (팀원) | **싸탈예정** |

<br>

## 프로젝트 개요
### 프로젝트 배경

### 프로젝트 목적

### 기대 효과


## 프로젝트 기술 정보
<!-- no toc -->
### 💻 Frontend

<!-- no toc -->
### 🖥 Backend

<!-- no toc -->
### 🧪 기타

<!-- no toc -->
### 🌐 사용된 외부 API

| API 이름                | 설명                                 | 환경변수 키           |
|-------------------------|--------------------------------------|------------------------|
| 금융감독원 예금/적금 API | 금융 상품(정기예금, 적금 등) 정보 제공 | `FINANCE_API_KEY`      |
| 한국수출입은행 환율 API  | 실시간 환율 정보 조회                 | `EXCHANGE_API_KEY`     |
| 청년정책 API             | 청년 대상 정책 정보 검색              | `POLICY_API_KEY`       |
| YouTube 검색 API        | 영상 콘텐츠 검색 및 출력              | `YOUTUBE_API_KEY`      |
| OpenAI GPT API          | 챗봇 응답 생성                        | `CHATBOT_API_KEY`      |
<!-- no toc -->
### ⚙️ 로컬 실행 방법

<!-- no toc -->
#### 🔹 Frontend 
```bash
```
<!-- no toc -->
#### 🔹 Backend
```bash
```
<!-- no toc -->
### 📁 프로젝트 구조
<details>
<summary>프로젝트 구조 트리</summary>

<pre>
project/
├── back/                       # Django Backend
│   ├── accounts/               # 회원가입 및 사용자 인증 처리
│   ├── articles/               # 커뮤니티 데이터 처리
│   ├── chatbot/                # 챗봇 대화 및 추천 시스템
│   ├── finances/               # 금융 상품 데이터 처리
│   ├── policies/               # 정책 데이터 처리
│   ├── finproject/             # 프로젝트 루트
│   ├── settings.py             # 기타 설정 파일
│   └── manage.py
│
├── front/                      # Vue 3 Frontend
│   ├── public/                 # 정적 자산
│   ├── src/
│   │   ├── components/         # UI 컴포넌트
│   │   ├── router/             # Vue Router 설정
│   │   ├── stores/             # Pinia 상태 관리 모듈
│   │   ├── views/
│   │   │   ├── Chatbot/        # 챗봇 UI 및 프로필
│   │   │   ├── Community/      # 게시글 생성/조회/수정/상세 페이지
│   │   │   ├── Policy/         # 정책 관련 페이지 및 하위 금융 상품
│   │   │   │   ├── Finance/    # 예금, 적금, 환율 등 금융 정보
│   │   │   └── UserPage/       # 로그인, 회원가입, 마이페이지 관련
│   │   ├── App.vue             # 루트 컴포넌트
│   │   └── main.js
│
├── .env.example                # 환경 변수 예시 파일
└── README.md                   # 프로젝트 설명 문서
</pre>

</details>
<br>

## 디자인 목업 및 데이터 베이스 모델링(ERD)
<!-- no toc -->
### 🎨 디자인 목업

<!-- no toc -->
### 📊 ERD

<!-- no toc -->
### API 명세서

<details>
<summary>기능1 명세서</summary>

</details>

<br>

<details>
<summary>기능2 명세서</summary>

</details>

<br>

<details>
<summary>기능3 명세서</summary>

</details>

<br>

<details>
<summary>기능4 명세서</summary>

</details>

<br>

<details>
<summary>기능5 명세서</summary>

</details>

## AI 및 알고리즘에 대한 기술적 설명
사용자 신상정보 기반 정책 필터링(DB 쿼리)과 GPT의 자연어 분기(정책 추천 vs 일반 대화)를 결합합니다.
정책 추천의 정밀도는 DB의 코드값 매칭(AND/OR 조합)과 금리혜택 우선 순위, 그리고 GPT의 대화 의도 분류에 의해 결정됩니다.

1. 사용자 프로필 정보 확인 및 검증
  - 로그인한 사용자의 신상정보(나이, 지역, 학력, 취업상태, 결혼상태)를 가져옵니다.
  - 프로필이 없거나 필수 정보가 모두 입력되지 않은 경우, 정책 추천을 진행하지 않고 정보 입력을 유도합니다.

2. 정책 추천을 위한 조건 필터링
  - 정책 추천은 다음과 같은 OR/AND 조건으로 필터링됩니다.
    - 사용자의 학력 코드 또는 '전체 학력'(SCHOOL_ANY)
    - 사용자의 직업 코드 또는 '전체 직업'(JOB_ANY)
    - 사용자의 결혼상태 코드 또는 '전체 결혼상태'(MARRIAGE_ANY)
    - 이 조건을 Q 객체로 조합하여, 사용자에게 적용 가능한 정책만 필터링합니다.

3. 금리혜택 정책 우선 추천
  - 정책 중 plcyKywdNm(정책 키워드명)에 "금리혜택"이 포함된 정책을 우선적으로 추천합니다.
  - 금리혜택 정책이 없으면, 기타 정책을 추천 대상으로 합니다.

4. 추천 정책 후보 선정 
  - 필터링한 정책 중, 금리혜택 정책 2개를 우선 추천합니다.
  - 부족할 경우 기타 정책에서 최대 2개까지 보충합니다.
  - 정책명만 리스트로 추출하여 응답에 포함시킵니다.

5. 시스템 프롬프트 및 GPT 분기
  - 시스템 프롬프트에 사용자 프로필과 정책 추천 가능 여부를 요약해서 사용자의 입력 메시지와 함께 GPT에게 전달합니다.
  - 추천이 필요한 상황인지(예: "내게 맞는 정책 알려줘") 판단하도록 합니다.
  - GPT의 응답은 반드시 { "is_recommend": true/false, "text": "..." }의 JSON 형식이 되도록 강제합니다.

6. 최종 응답 분기 및 반환
  - is_recommend: true로 판단하고, 실제 추천 정책이 존재하면 추천 정책명 리스트와 GPT 보조 설명을 함께 반환합니다.
  - is_recommend: false로 판단한다면 일반 대화 응답으로 반환합니다.


## 서비스 대표 기능들에 대한 설명

### 1. 메인 페이지
<details>
<summary>메인페이지 화면 보기</summary>

</details>

### 2. 회원가입 및 로그인
<details>
<summary>회원가입 및 로그인 화면 보기</summary>

</details>

### 3. 마이페이지
<details>
<summary>마이페이지 화면 보기</summary>

</details>

### 4. 청년 정책 및 금융 정보
<details>
<summary>청년 정책 및 금융 정보 화면 보기</summary>

</details>

### 5. 청년 센터 검색
<details>
<summary>청년 센터 검색 화면 보기</summary>

</details>


### 6. 커뮤니티 기능
<details>
<summary>커뮤니티 화면 보기</summary>

</details>


## 기타
### Known Error

### Unknown Error

### 향후 계획

