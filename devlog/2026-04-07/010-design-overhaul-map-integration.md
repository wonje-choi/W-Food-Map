# 디자인 테마 변경 + 관리자 페이지 지도 통합 + API 안정화

- **ID**: 010
- **날짜**: 2026-04-07
- **유형**: 기능 추가 / 버그 수정 / 설정 변경

## 작업 요약
전체 디자인 테마를 indigo에서 orange/amber 따뜻한 톤으로 변경하고, 관리자 페이지(식당/요청/설정)에 지도 컴포넌트를 통합했다. 대시보드 API에 방어 코드를 추가하고, 하드코딩된 비밀번호를 파일 기반으로 분리했으며, collector 필드 목록을 보완했다.

## 변경 파일 목록

### FN-0031: NG0900 에러 수정
- `page.admin.settings/view.ts`: `loadCategories()`, `loadRegions()`에서 `res.data` → `res.data.rows || []`

### FN-0032: 디자인 테마 변경 (이전 세션)
- `component.admin.sidebar/view.pug`: 로고 🍽, indigo → orange 네비게이션
- `layout.admin/view.pug`: bg-stone-50, border-orange-100
- `layout.empty/view.pug`: 로딩 스피너 text-orange-500
- `page.access/view.pug`, `view.scss`: 로그인 페이지 orange 테마

### FN-0033: 지도 페이지 디자인 (이전 세션)
- `page.map/view.pug`: 전체 orange/amber 테마 적용

### FN-0034: 대시보드 디자인 (이전 세션)
- `page.admin.dashboard/view.pug`: 이모지 아이콘 통계 카드

### FN-0035: 식당 관리 페이지 지도 추가
- `page.admin.restaurants/view.ts`: showMap, selectedRestaurantId, selectForMap(), onMarkerClick(), toggleMap() 추가
- `page.admin.restaurants/view.pug`: 테이블+지도 split 레이아웃, 행 클릭→마커 하이라이트, orange 테마 전면 적용

### FN-0036: 요청 관리 페이지 지도 추가
- `page.admin.requests/view.ts`: showMap, selectedRequestId, selectForMap(), onMarkerClick(), toggleMap() 추가
- `page.admin.requests/view.pug`: 테이블+지도 split, 상세 모달 내 지도 미리보기 추가, orange 테마 적용

### FN-0037: 설정 페이지 디자인 개선
- `page.admin.settings/view.ts`: selectedRegionId, selectRegion(), onRegionMarkerClick() 추가, 비밀번호 변경 관련 변수/메서드 추가
- `page.admin.settings/view.pug`: 탭 이모지 추가, 지역 탭에 지도 미리보기, 비밀번호 탭 신규 추가, orange 테마 전면 적용

### FN-0038: 대시보드 API 방어 코드
- `page.admin.dashboard/api.py`: review_summary, menu, restaurant, category 테이블 접근 try/except 래핑

### FN-0039: 비밀번호 config 분리
- `page.access/api.py`: 하드코딩 비밀번호 → data/admin_config.json 파일 기반으로 변경, change_password() 함수 추가
- `page.admin.settings/api.py`: change_password() API 추가

### FN-0040: collector 필드 업데이트
- `model/struct/collector.py`: _merge_data() 필드 목록에 min_price, max_price, price_range 추가

### FN-0041: 클린 빌드
- 클린 빌드(clean: true) 성공
