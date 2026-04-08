# 네이버 대량 수집, 자동 검색, 등록 요청 게시판 구현

- **ID**: 002
- **날짜**: 2026-04-07
- **유형**: 기능 추가

## 작업 요약
네이버 검색 API를 활용한 카테고리별 대량 식당 수집 기능, 맛집 지도에서 DB 미등록 식당의 네이버 자동 검색 및 등록 요청 기능, 관리자 요청 게시판 페이지를 구현하였다.

## 변경 파일 목록

### DB Model
- `src/model/db/restaurant_request.py` — 신규 생성. 등록 요청 테이블 스키마 (id, name, address, lat, lng, phone, category_id, naver_place_id, description, requester_note, naver_data, status, admin_note, created, updated)
- `src/model/struct.py` — _init_tables에 "restaurant_request" 추가

### Struct
- `src/model/struct/collector.py` — 전면 재작성. CATEGORY_KEYWORDS(14분류×7~11키워드), REGIONS(17지역), SUB_AREAS(19세부지역) 데이터 추가. batch_collect(), search_naver(), _search_naver_local(), _parse_naver_item() 메서드 구현

### 관리자 설정 (네이버 API 키)
- `src/app/page.admin.settings/api.py` — get_naver_config(), save_naver_config() 함수 추가
- `src/app/page.admin.settings/view.ts` — naverClientId, naverClientSecret 필드 및 로드/저장 메서드 추가
- `src/app/page.admin.settings/view.pug` — "네이버 API" 탭 UI 추가

### 관리자 식당관리 (일괄 수집)
- `src/app/page.admin.restaurants/api.py` — batch_collect() 엔드포인트 추가
- `src/app/page.admin.restaurants/view.ts` — batchCollect() 메서드, 진행률 상태 추가
- `src/app/page.admin.restaurants/view.pug` — 일괄 수집 패널 (프로그레스바, 카테고리별 결과) 추가

### 맛집 지도 (자동 검색 + 등록 요청)
- `src/app/page.map/api.py` — naver_search(), create_request() 함수 추가
- `src/app/page.map/view.ts` — naverSearch(), submitRequest() 메서드, 네이버 검색 상태 변수 추가
- `src/app/page.map/view.pug` — 네이버 검색 결과 UI, 등록 요청 입력/버튼 추가

### 관리자 요청 게시판 (신규 페이지)
- `src/app/page.admin.requests/app.json` — 신규 생성 (viewuri: /admin/requests, controller: admin, layout: layout.admin)
- `src/app/page.admin.requests/api.py` — list, detail, approve, reject, delete, stats 엔드포인트
- `src/app/page.admin.requests/view.ts` — 필터, 검색, 페이지네이션, 승인/거절 모달 로직
- `src/app/page.admin.requests/view.pug` — 통계 카드, 필터 탭, 테이블, 상세 모달 UI
- `src/app/page.admin.requests/view.scss` — :host 스타일

### 사이드바
- `src/app/component.admin.sidebar/view.pug` — "요청 게시판" 메뉴 항목 추가, 대시보드 active 조건에 /admin/requests 제외 처리
