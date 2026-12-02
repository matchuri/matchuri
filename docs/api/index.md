# 도메인별 API

기존 API 조회는 해당 도메인에서 시작합니다. 정확한 method·path·필드·폐기 표시는 Controller·DTO와 `/docs/openapi`에서 확인합니다.

| 도메인 | 계약과 정책 |
| --- | --- |
| 홈 | [화면 조합과 상태](./home.md) |
| 인증 | [세션·로그인·로그아웃](./auth-session.md) · [소셜 로그인](./auth-google-oauth2.md) · [이메일 인증·계정 복구](./auth-email-verification.md) |
| 회원 | [자체 가입](./member-local-signup.md) · [프로필](./member-profile.md) · [프리셋 이미지](./member-profile-image.md) · [탈퇴·삭제](./member-deletion.md) |
| 필수 약관 | [동의·오류·온보딩](./member-required-agreements.md) · [검증 시나리오](./member-required-agreements-test-scenarios.md) |
| 메뉴 | [카탈로그](./menu-catalog.md) · [참조 데이터](./menu-reference.md) |
| 추천·그룹 | [개인·비회원 추천](./recommendation.md) · [그룹·추천·투표](./group.md) |
| 실시간 | [서버 이벤트 계약](./realtime.md) · [프론트 연동](./realtime-frontend-guide.md) |
| 운영 | [헬스체크 응답 해석](./health.md) |

새 API ID를 부여하거나 경로 버전을 바꿀 때는 [번호 정책](./api-numbering-policy.md), 문서화 방식을 바꿀 때는 [OpenAPI 결정](../decisions/api-docs-strategy.md)을 확인합니다. ID와 flow tag의 기준은 `OpenApiConfig.API_OPERATION_METADATA`입니다.

`audit_api_contract.py --strict`는 BE Controller 매핑과 OpenAPI 등록 정보의 누락·중복을 확인합니다. 필드 호환성은 응답 DTO와 FE client·mapper를 대조하고, 행동은 해당 테스트로 검증합니다.
