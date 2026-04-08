# 관리자 페이지 구현 및 빌드

- **ID**: 004
- **날짜**: 2026-04-06
- **유형**: 기능 추가

## 작업 요약
관리자 대시보드(통계), 식당 관리(CRUD + 네이버 데이터 수집), 설정(카테고리/지역 CRUD) 페이지를 구현하고, 전체 프로젝트 클린 빌드를 완료했다.

## 변경 파일 목록

### 관리자 대시보드
- `src/app/page.admin.dashboard/` — 통계 카드 (총 식당/리뷰/광고리뷰/메뉴 수) + 카테고리 분포

### 식당 관리
- `src/app/page.admin.restaurants/api.py` — CRUD + collect 엔드포인트
- `src/app/page.admin.restaurants/view.ts` — CRUD 폼, 메뉴 관리, 수집 모달
- `src/app/page.admin.restaurants/view.pug` — 식당 목록 테이블, 생성/수정 모달, 수집 패널
- `src/app/page.admin.restaurants/view.scss` — :host 스타일

### 설정
- `src/app/page.admin.settings/api.py` — 카테고리/지역 CRUD
- `src/app/page.admin.settings/view.ts` — 탭 전환, 카테고리/지역 폼 관리
- `src/app/page.admin.settings/view.pug` — 카테고리/지역 테이블 + 모달 폼
- `src/app/page.admin.settings/view.scss` — :host 스타일
