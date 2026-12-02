# 설계 결정

선택 이유나 재검토 조건이 필요한 주제에서 시작합니다.

| 주제 | 결정 |
| --- | --- |
| 제품과 언어 | [핵심 신념](./core-beliefs.md) · [도메인 용어](./domain-language.md) |
| 개발 기준의 위치 | [문서·Skill·자동 검증의 소유권](./documentation-source-of-truth.md) |
| 백엔드 구조·운영 | [코드 품질과 절충](./backend-code-quality.md) · [배포 인프라](./backend-deployment-infrastructure.md) · [시드 데이터 전략](./seed-data-strategy.md) |
| API | [OpenAPI 전략](./api-docs-strategy.md) · [Mock 계약과 전환](./mock-api-contract-first.md) |
| 인증 | [OAuth2 공급자 확장](./oauth2-provider-extensibility.md) · [인가 요청 저장과 502 대응](./oauth2-authorization-request-storage.md) · [이메일 인증·계정 복구](./email-verification-and-account-recovery.md) |
| 회원 온보딩 | [필수 약관 구조](./required-member-agreements.md) · [보호 API 접근](./required-agreements-api-access-policy.md) |
| 미결 판단 | [열린 의사결정](./open-decisions.md) |

여러 기능에 영향을 주거나, 절충의 이유가 코드만으로 드러나지 않거나, 같은 논의를 반복할 가능성이 클 때 결정과 근거를 남깁니다.
