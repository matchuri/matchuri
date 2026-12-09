---
name: matchuri-api-contract-sync
description: Matchuri BE API와 FE 소비 계약의 차이를 읽기 전용으로 대조한다. 명시적인 계약 감사나 BE 변경의 FE 호환성 확인에 사용하고, FE 쪽 수정 사항을 담당자에게 전달한다.
---

# Matchuri FE 소비 계약 대조

BE의 공개 계약과 FE가 실제 소비하는 계약을 읽기 전용으로 대조한다. BE API 변경은 `matchuri-backend-api-change` 절차를 따르고, FE 구현과 검증은 FE 담당자가 맡는다.

## 대조 절차

1. 해당 도메인의 `docs/api/`, BE Controller와 request·response DTO, OpenAPI의 관련 항목에서 method·path, 인증 조건, 응답과 실패 계약을 확인한다. API ID와 flow tag는 `OpenApiConfig.API_OPERATION_METADATA`에서 확인한다.
2. FE의 해당 feature에서 `infrastructure/api`의 client·DTO·mapper, domain type, 필요한 hook·usecase·selector와 오류 UI를 읽는다.
3. 런타임 payload와 FE가 소비하는 필드·null 허용·상태를 대조한다. 오류 분기는 실제 `error.code`, SSE는 이벤트 이름과 payload 구조를 확인한다.
4. 확인한 양쪽 파일과 호환성 차이를 기록한다. FE 변경이 필요하면 소비 위치, 필요한 필드·상태·오류 분기, BE 적용 시점을 담당자에게 전달한다.

## Harness

`python app/backend/scripts/audit_api_contract.py --root app/backend --strict`는 BE Controller와 OpenAPI 등록 정보의 누락·중복을 검사한다. FE 소비 필드와 DTO 호환성은 양쪽 소스를 확인할 수 있는 작업에서 대조한다.
