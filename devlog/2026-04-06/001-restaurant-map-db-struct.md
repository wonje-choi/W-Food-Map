# 맛집 지도 DB 설계 및 Struct 구현

- **ID**: 001
- **날짜**: 2026-04-06
- **유형**: 기능 추가

## 작업 요약
맛집 지도 웹앱을 위한 데이터베이스 스키마 6개 테이블(restaurant, review_summary, category, region, menu, user)을 설계하고, Peewee ORM 기반 DB Model과 비즈니스 로직 Struct를 구현했다. Haversine 반경 검색, 광고 필터링, 신뢰도 점수 계산, 영업 상태 판별 등 핵심 비즈니스 로직을 포함한다.

## 변경 파일 목록

### Config
- `config/database.py` — SQLite base namespace 설정

### DB Model
- `src/model/db/restaurant.py` — 식당 테이블 (21개 필드)
- `src/model/db/review_summary.py` — 리뷰 요약 테이블
- `src/model/db/category.py` — 카테고리 테이블
- `src/model/db/region.py` — 지역 테이블
- `src/model/db/menu.py` — 메뉴 테이블

### Struct
- `src/model/struct.py` — Composite Struct (테이블 자동 생성, 시드 데이터)
- `src/model/struct/restaurant.py` — Restaurant Sub-Struct (검색, 상세, 추천)
- `src/model/struct/collector.py` — Collector Sub-Struct (네이버 API 수집, 광고 감지)
