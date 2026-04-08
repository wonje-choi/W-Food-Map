# Layout detectChanges 크래시 수정

- **ID**: 004
- **날짜**: 2026-04-07
- **유형**: 버그 수정

## 작업 요약
모든 Layout 컴포넌트(admin, empty, sidebar)에 `ChangeDetectorRef`와 `Router` 주입 누락으로 `service.render()` 호출 시 `this.app.ref.detectChanges()` 크래시 발생. constructor에 주입 추가 및 `service.init(this)` 호출 통일로 해결.

## 변경 파일 목록

### layout.admin (FN-0017)
- `src/app/layout.admin/view.ts`: constructor에 `ref: ChangeDetectorRef`, `router: Router` 추가

### layout.empty (FN-0018)
- `src/app/layout.empty/view.ts`: constructor에 `ref: ChangeDetectorRef`, `router: Router` 추가

### layout.sidebar (FN-0019)
- `src/app/layout.sidebar/view.ts`: constructor에 `ref: ChangeDetectorRef`, `router: Router` 추가, `service.init()` → `service.init(this)` 변경

### 빌드 (FN-0020)
- 클린 빌드 수행 — 성공 (EsBuild 160ms)
- 빌드 결과에서 3개 Layout 모두 ref/router 주입 확인
