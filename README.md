# AI Draft

공지사항, FAQ, 기존 답변 데이터를 기반으로 반복 민원·상담 문의의 답변 초안을 생성하는 RAG 기반 AI 시스템입니다.

사용자의 문의를 바로 생성형 AI에 전달하지 않고, 내부에 적재된 공지사항과 FAQ에서 관련 근거를 먼저 검색한 뒤 Gemini API에 함께 전달하여 답변 초안을 생성합니다. 답변자는 생성된 초안을 검토하고 수정한 뒤 최종 답변으로 저장할 수 있습니다.

## 프로젝트 개요

학교 행정 문의에는 장학금, 수강신청, 예비군, 증명서 발급처럼 비슷한 질문이 반복되는 경우가 많습니다. 담당자는 매번 공지사항이나 FAQ를 찾아 답변을 작성해야 하므로 시간이 많이 들고, 답변 품질도 담당자에 따라 달라질 수 있습니다.

이 프로젝트는 반복 문의 대응 시간을 줄이고 답변의 일관성을 높이기 위해 다음 흐름으로 동작합니다.

1. 사용자가 문의 제목과 내용을 등록합니다.
2. 서버가 질문을 전처리하고 카테고리를 예측합니다.
3. 질문을 임베딩하여 ChromaDB에서 관련 공지사항·FAQ를 검색합니다.
4. score 0.6 이상인 참고 문서만 Gemini API에 전달합니다.
5. Gemini가 참고 문서 본문을 기반으로 답변 초안을 생성합니다.
6. 답변자가 초안을 검토·수정한 뒤 최종 답변으로 저장합니다.

## 주요 기능

- 문의 등록 및 조회
- 답변자용 문의 목록 및 상세 조회
- 공지사항/FAQ 기반 유사 문서 검색
- 기존 답변 Cache DB 검색
- Gemini API 기반 답변 초안 생성
- 담당자 검토 후 최종 답변 저장
- 문의 등록자/답변자 UI 분리

## 프로젝트 구조

```text
ai-draft
├─ ai-draft-frontend   # React 프론트엔드
└─ ai-draft-server     # FastAPI 백엔드
```

## 기술 스택

### Frontend

- React
- JavaScript
- HTML/CSS

### Backend

- Python
- FastAPI
- MySQL
- ChromaDB
- BAAI/bge-m3
- Gemini API

## 데이터 구성

실제 공지사항/FAQ JSON 파일과 ChromaDB 데이터는 개인정보 및 내부 데이터 보호를 위해 GitHub에 포함하지 않습니다.

제외된 파일:

```text
ai-draft-server/.env
ai-draft-server/app/data/reference_documents.json
ai-draft-server/app/data/cache_answers.json
ai-draft-server/app/data/chroma_db/
```

데이터 적재에 필요한 파일은 아래 이름으로 직접 준비해야 합니다.

```text
ai-draft-server/app/data/reference_documents.json
ai-draft-server/app/data/cache_answers.json
```

## 백엔드 실행 방법

백엔드 폴더로 이동합니다.

```bash
cd ai-draft-server
```

가상환경을 생성하고 활성화합니다.

```bash
python -m venv .venv
.venv\Scripts\activate
```

의존성을 설치합니다.

```bash
pip install -r requirements.txt
```

`.env.example` 파일을 복사해 `.env` 파일을 만들고 환경 변수를 설정합니다.

```bash
copy .env.example .env
```

필요한 값:

- MySQL 접속 정보
- Gemini API Key
- ChromaDB 컬렉션 설정
- CORS 허용 주소

서버를 실행합니다.

```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

## 프론트엔드 실행 방법

프론트엔드 폴더로 이동합니다.

```bash
cd ai-draft-frontend
```

의존성을 설치합니다.

```bash
npm install
```

개발 서버를 실행합니다.

```bash
npm start
```

브라우저에서 접속합니다.

```text
http://localhost:3000
```

## 데이터 적재

공지사항/FAQ JSON 데이터를 ChromaDB에 적재합니다.

```bash
python -m app.scripts.load_reference_json_to_chroma
```

기존 답변 캐시 데이터를 ChromaDB에 적재합니다.

```bash
python -m app.scripts.load_cache_to_chroma
```

MySQL 원본 데이터에서 공지사항/FAQ를 적재하는 스크립트도 포함되어 있습니다.

```bash
python -m app.scripts.load_mysql_source_to_chroma
```

## 주요 API

```text
POST /public/inquiries
GET  /public/inquiries/{inquiry_id}
GET  /admin/inquiries
POST /admin/inquiries/{inquiry_id}/cache-answer
POST /admin/inquiries/{inquiry_id}/ai-draft
POST /admin/inquiries/{inquiry_id}/answer
```

## 구현 특징

- 참고 문서 score가 0.6 이상일 때만 Gemini API에 전달
- Gemini에 참고 문서 제목뿐 아니라 실제 본문 chunk까지 전달
- 답변 초안은 담당자가 검토한 뒤 최종 답변으로 저장
- 실제 운영 전 계정 인증, 권한 관리, 공지 자동 수집 기능은 추가 개선 필요

## 주의 사항

- `.env` 파일은 GitHub에 올리지 않습니다.
- 실제 공지사항/FAQ JSON 파일은 GitHub에 올리지 않습니다.
- ChromaDB 로컬 데이터는 GitHub에 올리지 않습니다.
- Gemini API를 사용하려면 유효한 API Key가 필요합니다.
