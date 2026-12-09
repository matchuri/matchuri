# API 문서화 전략

코드 인접 OpenAPI 메타데이터로 계약을 작성하고 `/docs/openapi`와 `/docs/swagger-ui.html`에서 조회합니다. 팀이 이미 사용하는 `*Api` 인터페이스와 Swagger UI에 문서 생성을 모아, 2인 팀이 별도의 Spring REST Docs 스니펫 파이프라인을 함께 운영하는 비용을 줄입니다.

## 정보 소유권

| 질문 | 기준 |
| --- | --- |
| 경로·메서드, 요청·응답 형식, 인증과 예시 | Controller의 실제 HTTP 매핑, DTO, 코드 인접 OpenAPI 메타데이터와 생성 산출물 |
| 상태·권한·만료, 여러 호출을 잇는 흐름과 운영 전제 | [도메인별 API 문서](../api/index.md) |
| 실제 정상·실패 동작 | 서비스·도메인 테스트와 필요한 Controller 통합 테스트 |
| DTO 배치와 서비스 경계 | [백엔드 가이드](../backend/guide.md#dto-규칙) |
| 계약 변경 순서와 검증 | BE 소유 변경은 `.agents/skills/matchuri-backend-api-change/SKILL.md`. FE 소비 계약 대조와 담당자 전달은 루트 라우터를 따릅니다. |

`*Api` 인터페이스는 Tag·Operation·ApiResponses와 필요한 Parameter, Controller는 요청 매핑·입력 검증·서비스 호출, DTO는 필드 설명·예시·Bean Validation을 소유합니다. 실제 반환 payload와 Swagger용 wrapper를 분리해 문서 전용 타입이 런타임 계약을 바꾸는 일을 막습니다.

## Swagger가 보여줄 계약

- 인증이 필요한 API는 Bearer, 공개 API는 operation 단위 `security: []`로 표시합니다. 허용 경로와 실제 보안 필터를 기준으로 판단합니다.
- 입력은 필수 여부, 길이·허용 문자·패턴·enum·공백 조건을 설명하고 해석이 갈리는 값에는 허용·거절 예시를 둡니다.
- 성공 schema와 예시는 공통 `success/data/error` envelope 전체를 드러냅니다. 제네릭만으로 모호하면 문서 전용 wrapper를 사용합니다.
- 실패 예시는 `ApiResponse.failure(...)`, 실제 `ErrorCode#getCode()`, 기본 또는 포맷된 메시지, 빈 배열을 포함한 `error.details` 구조와 맞춥니다. Bean Validation과 path·query·body 검증 실패에서 `COMMON_INVALID_*`와 필드별 상세를 확인합니다.
- 한 HTTP 상태에서 클라이언트의 처리가 달라지면 코드별 예시를 둡니다. 같은 처리는 대표 예시와 가능한 코드 설명으로 묶습니다. 인증 필터의 토큰 누락·만료·무효, 관리자 권한 부족, 온보딩 차단 등 실제 예외 매핑을 구분합니다.
- 애플리케이션의 문서 경로 `/docs/**`는 공개 접근을 허용합니다. staging/prod의 외부 노출 보호는 Nginx Basic Auth가 담당합니다.

## 검증과 재검토

새 API는 대표 정상·실패 흐름을 각각 한 가지 이상 검증합니다. 필요한 경우 보안 필터, AuthenticationEntryPoint·AccessDeniedHandler, 검증 예외의 envelope·코드·details까지 실제 행동 테스트에서 확인합니다. Swagger/OpenAPI 산출물 전용 테스트는 작성하지 않습니다. 문서화 방식 자체, 예시 또는 인증 표기가 바뀌면 생성된 OpenAPI와 Swagger UI를 확인합니다.

메타데이터가 구현부를 압도하거나, API 변경이 잦아 예시 유지 비용이 커지거나, 문서 생성과 테스트 결과를 더 강하게 연결해야 할 때는 테스트 기반 문서 생성을 별도 설계 결정으로 재검토합니다.
