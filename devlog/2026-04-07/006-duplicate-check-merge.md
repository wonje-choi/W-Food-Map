# 식당 등록 시 중복 검사 및 데이터 병합

- **ID**: 006
- **날짜**: 2026-04-07
- **유형**: 기능 추가

## 작업 요약
식당 등록(create) 및 수집(collect/batch_collect) 시 이름+주소 기반 중복 검사 추가. 수집 시 자동 병합, 수동 등록 시 409 응답 후 사용자가 병합 여부 선택.

## 변경 파일 목록

### Model
- `src/model/struct/collector.py`: `save_restaurant()`에 이름+주소 기반 2차 중복 체크 추가, `_merge_data()` 헬퍼 추가 (빈 필드만 채움)

### Backend
- `src/app/page.admin.restaurants/api.py`: `create()`에 중복 체크 로직 추가 — 중복 시 409 반환, `force_merge=true` 파라미터로 병합 수행

### Frontend
- `src/app/page.admin.restaurants/view.ts`: `save()`에서 409 응답 처리 — "중복 식당 발견" 팝업 → "병합" 클릭 시 force_merge로 재호출
