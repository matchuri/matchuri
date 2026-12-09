---
name: matchuri-frontend-scope
description: Matchuri 작업을 frontend-only 범위로 제한한다. 화면, frontend API 연결, domain type, hook, 상태 처리, UI 리팩터링처럼 프론트엔드 담당자가 frontend와 직접 관련 문서만 수정하고 backend 변경은 계약 불일치와 후속 작업 보고로 남겨야 할 때 사용한다.
---

# Matchuri Frontend Scope

공통 수정 권한과 양쪽 작업의 진입점은 루트 `AGENTS.md`를 따른다.

## 범위

- `app/frontend/**`와 변경된 frontend 동작이나 기준에 직접 관련된 `docs/frontend/**`를 수정한다.
- 루트 공용 설정, 다른 문서, repo-local skill은 사용자가 해당 변경을 요청한 경우에만 수정한다.
- `app/backend/**`, OpenAPI metadata, `docs/api/**`는 계약 확인과 영향 분석에 사용한다.
- 레이어 의존 방향과 검증 명령은 `app/frontend/AGENTS.md`를 따른다.

## API 연결

1. backend code, OpenAPI metadata와 `docs/api/**`에서 현재 계약을 확인한다.
2. frontend API client, domain type, application logic와 UI를 현재 계약에 맞춘다.
3. frontend adapter 또는 mapping으로 해결 가능한 차이만 frontend 안에서 처리한다.
4. backend 계약 변경이 필요하면 필요한 endpoint, field, error code를 기록하고 backend를 수정하지 않는다.

## 보고

- 수정한 frontend 영역과 관련 문서
- 실행한 frontend 검증
- 영향받는 backend 영역, 발견한 API 계약 불일치와 필요한 후속 작업

