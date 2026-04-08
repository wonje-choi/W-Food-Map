# 네이버 지도 컴포넌트 및 메인 지도 페이지 구현

- **ID**: 003
- **날짜**: 2026-04-06
- **유형**: 기능 추가

## 작업 요약
네이버 지도 API v3 기반 재사용 가능한 지도 컴포넌트(component.map)를 구현하고, 메인 공개 지도 페이지(page.map)를 완성했다. 지역/카테고리/반경/키워드/단체/주차/영업중/평점/가격대/신뢰도 등 10개 필터, 즐겨찾기(localStorage), URL 공유, 길찾기 연동, 추천 기능을 포함한다.

## 변경 파일 목록

### 지도 컴포넌트
- `src/app/component.map/` — 네이버 지도 래핑 (마커, 원형 오버레이, 현재 위치, 즐겨찾기 표시)

### 메인 지도 페이지
- `src/app/page.map/view.ts` — 필터 상태 관리, localStorage 즐겨찾기, URL 파라미터 동기화
- `src/app/page.map/view.pug` — 좌측 사이드바(필터+리스트) + 우측 지도 + 상세 패널
- `src/app/page.map/api.py` — search, detail, favorites, recommend, regions, categories API
- `src/app/page.map/view.scss` — :host 스타일

### Angular 설정
- `src/angular/index.pug` — 네이버 지도 API 스크립트 태그 추가
