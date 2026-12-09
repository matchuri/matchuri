# Matchuri 작업 라우터

Matchuri는 점심 메뉴를 결정하는 비용을 줄입니다. MVP의 핵심은 후보 3개 안팎을 제시하고 투표로 최종 메뉴를 확정하는 것입니다.

## 작업 시작

Git 상태·diff·이력은 대상 저장소에서 확인합니다. 루트, `app/backend/`, `app/frontend/`, `app/perf/`, `app/artifacts/`는 독립 저장소입니다. 영역이 불명확하면 관련 코드 경로부터 확인합니다.

| 작업 | 첫 진입점 |
| --- | --- |
| BE 기능·리팩터링·리뷰 | `app/backend/AGENTS.md`와 `.agents/skills/matchuri-backend-scope/SKILL.md` → 해당 구현·테스트 |
| FE 화면·API 소비 | `app/frontend/AGENTS.md`와 `.agents/skills/matchuri-frontend-scope/SKILL.md` → 해당 feature |
| 기존 API 조회 | 해당 도메인의 `docs/api/` 문서. 위치를 모르면 `docs/api/index.md` |
| 명시적인 양쪽 계약 감사 또는 양쪽 수정 | 양쪽 라우터와 `.agents/skills/matchuri-api-contract-sync/SKILL.md`. 읽기 전용 감사는 대조한 근거와 차이를 보고하면 종료 |
| 제품·데이터·설계 판단 | `docs/product/index.md`, `docs/data/index.md`, `docs/decisions/index.md` 중 질문에 해당하는 곳 |
| 문서 관리·PR | 문서 배치·통합은 `.agents/skills/matchuri-doc-governance/SKILL.md`, 명시적인 PR 생성·수정은 `.agents/skills/matchuri-github-pr/SKILL.md` |
| 성능 테스트 | 이 작업에만 팀 공용 `app/perf/README.md`와 관련 시나리오를 참조 |

단일 영역의 수정 범위는 해당 scope Skill이 정합니다. 구현·리뷰 Skill을 함께 사용해도 이 범위가 넓어지지 않습니다. 상대 앱은 계약 확인·영향 분석을 위해 읽을 수 있습니다. 양쪽 앱 수정은 사용자가 명시적으로 요청한 경우에만 수행합니다.

## 기준과 검증

- 현재 동작은 코드·테스트, 정책과 설계 이유는 `docs/`에서 확인합니다. 동작·계약·데이터 정책·용어가 바뀌면 해당 문서를 갱신합니다. 개발 문서 홈은 `docs/README.md`입니다.
- BE의 단계별 테스트와 마지막 동작 변경 후 전체 테스트는 BE 라우터를 따릅니다. API 변경은 OpenAPI·Swagger·도메인 정책, 데이터 모델 변경은 JPA 검사와 정책 영향을 확인합니다.
- 문서 변경은 링크·중복·오래된 설명을 대조하고 루트에서 `python .agents/skills/matchuri-doc-governance/scripts/audit_docs.py --root . --strict`를 실행합니다.
- 일반 탐색은 대상 코드와 개발 문서에 한정합니다. Wiki는 명시적인 Wiki 작업에서만 엽니다. 사람용 소개·협업 안내는 GitHub Wiki에서 관리하며 공개 문서에서는 Wiki URL을 사용합니다. 내부 산출물은 명시적인 산출물 작업에서만 `app/artifacts/AGENTS.md`부터 엽니다.
- 운영 런북·실행 계획·개인 도구 설정은 개발 워크스페이스 밖의 비공개 공간에서 관리합니다.
