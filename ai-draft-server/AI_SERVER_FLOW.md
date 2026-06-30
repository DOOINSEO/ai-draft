# AI Draft Server 동작 흐름

이 서버는 FastAPI 기반 AI/API 서버입니다.

1. MySQL 문서를 ChromaDB에 적재
2. 문의에 대한 AI 답변 초안 생성
3. React 프론트엔드가 사용할 문의 관리 API 제공

## 전체 구조

```mermaid
flowchart TD
    MySQL["MySQL SOURCE_DOCUMENT"] --> Load["load_seed_to_chroma.py"]
    Load --> Chunk["content 청크 분할"]
    Chunk --> Embed["BGE-M3 임베딩"]
    Embed --> Chroma["ChromaDB 저장"]

    User["React 프론트엔드"] --> InquiryAPI["/inquiries API"]
    InquiryAPI --> Draft["AI 초안 생성"]
    Draft --> QueryEmbed["질문 BGE-M3 임베딩"]
    QueryEmbed --> Chroma
    Chroma --> Gemini["Gemini 답변 생성"]
    Gemini --> InquiryAPI
    InquiryAPI --> User
```

## 주요 파일 역할

```text
app/main.py
  FastAPI 앱 시작점입니다.
  /ai/draft, /inquiries API를 등록하고, / 와 /health 상태 확인 API를 제공합니다.

app/core/config.py
  MySQL, 청크 크기 등 환경설정을 관리합니다.
  DB 접속 정보는 환경변수로 받아 GitHub에 노출하지 않습니다.

app/api/draft.py
  기존 AI 초안 생성 API입니다.
  POST /ai/draft 요청을 받아 DraftResponse를 반환합니다.

app/api/inquiries.py
  새 문의 관리 API입니다.
  문의 등록, 목록 조회, 상세 조회, AI 초안 생성, 최종 답변 저장을 처리합니다.

app/services/inquiry_service.py
  문의 데이터를 서버 메모리에 저장하고 관리합니다.
  현재는 프로토타입용 메모리 저장 방식이라 서버 재시작 시 문의 목록은 사라집니다.

app/services/draft_service.py
  AI 초안 생성 공통 흐름입니다.
  /ai/draft와 /inquiries/{id}/ai-draft가 같은 로직을 재사용합니다.

app/repositories/mysql_repository.py
  MySQL SOURCE_DOCUMENT 테이블에서 qna, notice 데이터를 가져옵니다.

app/services/reference_mapper_service.py
  MySQL row를 ChromaDB 문서로 변환합니다.
  content만 청크로 나누고, title/category는 청크 문맥 보강용으로 붙입니다.

app/services/embedding_service.py
  BGE-M3 임베딩을 담당합니다.
  문서 적재와 질문 검색 모두 같은 BGE-M3 모델을 사용합니다.

app/repositories/chroma_repository.py
  ChromaDB 저장과 검색을 담당합니다.
  PersistentClient를 사용하므로 ChromaDB 벡터는 재부팅 후에도 유지됩니다.

app/services/retrieve_service.py
  사용자 질문을 임베딩하고 ChromaDB에서 유사 청크를 검색합니다.

app/services/generate_service.py
  검색된 참고 문서가 있을 때 Gemini 답변 생성을 호출합니다.

app/clients/llm_client.py
  Gemini API 호출과 프롬프트 구성을 담당합니다.

app/services/draft_cache_service.py
  동일 질문에 대한 답변을 메모리에 캐싱합니다.

```

## 데이터 적재 흐름

적재 명령:

```powershell
.\.venv\Scripts\python.exe -m app.scripts.load_seed_to_chroma
```

내부 흐름:

```mermaid
sequenceDiagram
    participant Script as load_seed_to_chroma.py
    participant Seed as seed_service.py
    participant MySQL as mysql_repository.py
    participant Mapper as reference_mapper_service.py
    participant Embed as embedding_service.py
    participant Chroma as chroma_repository.py

    Script->>Seed: seed_chroma_from_source(force=True)
    Seed->>Chroma: 기존 컬렉션 초기화
    Seed->>MySQL: SOURCE_DOCUMENT 조회
    MySQL-->>Seed: qna / notice rows
    Seed->>Mapper: content 청크 문서로 변환
    Mapper-->>Seed: Chroma documents
    Seed->>Embed: BGE-M3 임베딩
    Embed-->>Seed: embeddings
    Seed->>Chroma: upsert
```

MySQL 조회 조건:

```sql
WHERE LOWER(TRIM(source)) IN ('qna', 'notice')
  AND posted_date >= '2026-01-01'
```

content 청크 설정:

```text
CHUNK_SIZE = 900
CHUNK_OVERLAP = 150
```

예시:

```text
NOTICE-123
  -> NOTICE-123-CHUNK-0
  -> NOTICE-123-CHUNK-1
  -> NOTICE-123-CHUNK-2
```

각 청크는 다음 형태로 임베딩됩니다.

```text
Source Type: NOTICE
Category: ...
Title: ...
Content Chunk: ...
Keywords: ...
```

## 질문 처리 흐름

기존 AI API:

```text
POST /ai/draft
```

문의 관리 API에서 AI 초안 생성:

```text
POST /inquiries/{inquiry_id}/ai-draft
```

처리 순서:

```mermaid
sequenceDiagram
    participant API as API
    participant Cache as draft_cache_service.py
    participant Draft as draft_service.py
    participant Retrieve as retrieve_service.py
    participant Embed as embedding_service.py
    participant Chroma as chroma_repository.py
    participant Gemini as llm_client.py

    API->>Draft: title/content 전달
    Draft->>Cache: 동일 질문 캐시 확인
    alt cache hit
        Cache-->>Draft: cached DraftResponse
    else cache miss
        Draft->>Retrieve: 참고 청크 검색
        Retrieve->>Embed: 질문 BGE-M3 임베딩
        Retrieve->>Chroma: top_k=5 검색
        Chroma-->>Retrieve: 유사 청크
        Retrieve-->>Draft: 상위 references
        Draft->>Gemini: 답변 초안 생성
        Gemini-->>Draft: draftAnswer
        Draft->>Cache: 결과 저장
    end
    Draft-->>API: DraftResponse
```

주의: 요청 처리 중에는 MySQL 재적재를 하지 않습니다.
ChromaDB가 비어 있으면 references가 빈 목록으로 반환됩니다.
운영 전에 반드시 적재 스크립트를 먼저 실행해야 합니다.

## React 프론트엔드 연동 흐름

프론트엔드는 별도 React 프로젝트에서 작업합니다. React 화면은 이 FastAPI 서버의 API를 호출합니다.

React에서 만들 화면 기능:

```text
1. 문의 등록
2. 문의 목록 조회
3. 문의 선택
4. AI 초안 생성
5. AI 초안을 수정해서 최종 답변 저장
```

React가 사용하는 API:

```text
POST /inquiries
GET /inquiries
GET /inquiries/{id}
POST /inquiries/{id}/ai-draft
POST /inquiries/{id}/answer
```

## 현재 정리한 부분

운영 흐름에서 쓰지 않는 부분은 제거했습니다.

```text
JSON seed fallback 제거
histories 매핑 제거
hash 임베딩 백엔드 제거
깨진 한글 프롬프트/카테고리 문구 정리
```

현재는 MySQL SOURCE_DOCUMENT와 BGE-M3 기반 ChromaDB만 사용합니다.

## 주의점

```text
문의 관리 데이터는 현재 메모리 저장입니다.
서버를 끄면 /inquiries에 등록한 문의는 사라집니다.
ChromaDB 벡터는 디스크 저장이라 유지됩니다.
Gemini API를 쓰려면 GEMINI_API_KEY가 필요합니다.
BGE-M3는 CPU 환경에서 느릴 수 있습니다.
```

다음 단계에서 문의 데이터도 유지하려면 SQLite나 MySQL에 문의/답변 테이블을 추가하면 됩니다.
