# 네이버 지도 API 키 설정

- **ID**: 001
- **날짜**: 2026-04-07
- **유형**: 설정 변경

## 작업 요약
네이버 클라우드 플랫폼에서 발급받은 Client ID(`euojeov4gb`)를 `src/angular/index.pug`의 Maps API 스크립트 태그에 적용하여 지도 401 인증 오류를 해결했다. 추가로 manifest.json/sw.js 관련 불필요한 참조를 제거했다.

## 변경 파일 목록
### Angular 설정
- `src/angular/index.pug`: `ncpKeyId=YOUR_NCP_KEY_ID` → `ncpKeyId=euojeov4gb` 변경, manifest link 및 ServiceWorker 등록 스크립트 제거
