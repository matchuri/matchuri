---
name: matchuri-frontend-scope
description: FE 담당자가 명시적으로 요청한 Matchuri 프론트엔드 작업의 수정 범위를 정한다. 화면, API 소비, 도메인 타입과 프론트엔드 전용 문서의 소유 범위를 확인한다.
---

# Matchuri Frontend Scope

FE 담당자가 별도 작업에서 이 스킬을 명시적으로 사용한다. 이 스킬은 FE 작업의 수정 범위를 정한다. 구현·리뷰 스킬을 함께 사용해도 그 범위는 동일하다.

## 범위

- `app/frontend/**`를 수정한다.
- 변경된 frontend 동작이나 기준에 직접 관련된 `docs/frontend/**`만 함께 수정한다.
- 루트 공용 설정, 다른 문서, repo-local skill은 사용자가 해당 변경을 요청한 경우에만 수정한다.
- 계약 확인과 영향 분석을 위해 `app/backend/**`와 `docs/api/**`를 읽을 수 있지만 수정하지 않는다.

## 경계

- `app/backend/**`를 수정하지 않는다.
- Controller, request/response DTO, service, domain model, entity, migration, backend config와 test를 수정하지 않는다.
- OpenAPI metadata와 `docs/api/**`의 API 계약을 임의로 변경하지 않는다.
- 다른 스킬이 backend 변경을 안내하더라도 실행하지 않는다.
- 범위 밖 변경이 완료에 필요하면 임의로 범위를 넓히지 말고 후속 작업으로 보고한다.

## API 연결

1. backend code, OpenAPI metadata와 `docs/api/**`에서 현재 계약을 확인한다.
2. frontend API client, domain type, application logic와 UI를 현재 계약에 맞춘다.
3. frontend adapter 또는 mapping으로 해결 가능한 차이만 frontend 안에서 처리한다.
4. backend 계약 변경이 필요하면 필요한 endpoint, field, error code를 기록하고 backend를 수정하지 않는다.

양쪽 계약의 읽기 전용 대조는 `matchuri-api-contract-sync`를 사용한다. 구현 변경은 필요한 근거와 함께 해당 저장소 담당자에게 전달한다.

## 충돌 처리

- `matchuri-backend-scope`가 함께 요청되면 서로 충돌하므로 수정 전에 범위를 확인한다.
- `matchuri-api-contract-sync`와 함께 사용해도 수정 범위는 FE가 소유한 파일이다.

## 보고

- 수정한 frontend 영역과 관련 문서
- 실행한 frontend 검증
- 발견한 API 계약 불일치와 필요한 backend 후속 작업
- 의도적으로 수정하지 않은 backend 영역

