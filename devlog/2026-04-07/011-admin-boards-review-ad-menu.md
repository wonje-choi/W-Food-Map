# 관리자 게시판 3종 추가 (리뷰/광고/메뉴)

- **ID**: 011
- **날짜**: 2026-04-07
- **유형**: 기능 추가

## 작업 요약
관리자 페이지에 리뷰 관리, 광고 관리, 메뉴 관리 게시판 3종을 추가했다. 기존 review_summary, menu 테이블을 그대로 활용하며, 사이드바에 새 메뉴 항목 3개를 추가하고 클린 빌드를 완료했다.

## 변경 파일 목록

### 신규 생성 — 리뷰 관리 (page.admin.reviews)
- `src/app/page.admin.reviews/app.json` — viewuri: /admin/reviews
- `src/app/page.admin.reviews/api.py` — list/get/update/delete/toggle_ad/stats
- `src/app/page.admin.reviews/view.ts` — 리뷰 목록, 필터(광고/출처), 상세 모달
- `src/app/page.admin.reviews/view.pug` — 테이블 게시판, 통계 바, 상세 모달
- `src/app/page.admin.reviews/view.scss` — :host 블록

### 신규 생성 — 광고 관리 (page.admin.ads)
- `src/app/page.admin.ads/app.json` — viewuri: /admin/ads
- `src/app/page.admin.ads/api.py` — list/stats/toggle_ad/bulk_toggle/delete
- `src/app/page.admin.ads/view.ts` — 광고 목록, 체크박스 일괄 처리, 통계
- `src/app/page.admin.ads/view.pug` — 통계 카드, 테이블, TOP10 식당, 일괄 토글
- `src/app/page.admin.ads/view.scss` — :host 블록

### 신규 생성 — 메뉴 관리 (page.admin.menus)
- `src/app/page.admin.menus/app.json` — viewuri: /admin/menus
- `src/app/page.admin.menus/api.py` — restaurants/list/create/update/delete/bulk_delete
- `src/app/page.admin.menus/view.ts` — 메뉴 CRUD, 식당 필터, 정렬, 등록/수정 모달
- `src/app/page.admin.menus/view.pug` — 테이블, 정렬 헤더, 등록/수정 모달
- `src/app/page.admin.menus/view.scss` — :host 블록

### 수정 — 사이드바
- `src/app/component.admin.sidebar/view.pug` — 리뷰/광고/메뉴 메뉴 3개 추가, 대시보드 isActive 조건 업데이트, 구분선 추가
